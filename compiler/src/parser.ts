// Tokens to the tree: statements by recursive descent, expressions by
// precedence climbing over perlop's table (D29). What a word or an
// operator means comes from the table of names; the rules of the language
// (which `use`, which integers) are the checker's.
import { refuse } from './errors.ts';
import { AND_ROW, COMMA_ROW, CUT_WORDS, HELD_PACKAGES, NAMED_UNARY_ROW, NAMES, NAME_MAX_LENGTH, OPERATORS, PERL_KEYWORDS, PERL_WORDS, PRAGMAS, PRECEDENCE, REPRESENTATIONS, TERNARY_ROW, TYPE_NAMES, infixOp, isFileTest, isLabel, listFn, isVersionString, prefixOp, stepOp } from './names.ts';
import type { Index, Key, Piece, Token } from './lexer.ts';
import { compileRegex } from './regex.ts';
import type { Regex } from './regex.ts';
import { compileTrans } from './trans.ts';
import type { Arm, ArrayVar, Attribute, CallRef, Chain, Class, Deref, Elem, Expr, Field, HashOp, Label, Param, Pos, Program, Role, Sderef, Stmt, Sub, TypeAnn, Var } from './ast.ts';

// A token as a diagnostic names it. A string is shown if it is short.
const show = (t: Token): string =>
    t.kind === 'eof' ? 'the end of the file'
    : t.kind === 'int' || t.kind === 'num' || t.kind === 'version' ? t.text
    : t.kind === 'str' ? (t.text.length <= 20 && !t.text.includes('\n') ? t.text : 'a string')
    : `'${t.text}'`;

// Something else was wanted where `t` stands. A word that is one of perl's
// operators and not one of the language's (`isa`) gets the answer the
// symbols get from the lexer.
const unexpected = (t: Token, wanted: string): never =>
    t.kind === 'word' && OPERATORS.has(t.text) && !infixOp(t.text) && !prefixOp(t.text)
        ? refuse(`'${t.text}' is not in the language yet`, t.pos)
        : t.kind === 'word' && CUT_WORDS.has(t.text)
        ? refuse(`'${t.text}' is not in the language (${CUT_WORDS.get(t.text)})`, t.pos)
        : refuse(`expected ${wanted}, found ${show(t)}`, t.pos);

// perl's bitwise operators that warn of a numeric comparison as an operand
// (step 22b, T489), and those comparisons.
const BITWISE = new Set(['&', '|', '^']);
const NUMERIC_COMPARISONS = new Set(['==', '!=', '<', '>', '<=', '>=', '<=>']);

// The operators that may follow `rand` or `srand` with no argument (step
// 22c, T488): none can begin a value, and perl reads each as an operator,
// in silence.
const AFTER_BARE = new Set(['==', '!=', '>', '>=', '|', '^', '&&', '||', '>>']);

// The postfix forms of the whole container through a reference (step 13b).
const WHOLE_OPS = new Set(['->@*', '->%*', '->$#*']);

// `if`, `unless`, `while` and `until`, which may follow a statement.
const isModifier = (t: Token): boolean => {
    const kind = t.kind === 'word' ? NAMES.get(t.text)?.kind : undefined;
    return kind === 'if' || kind === 'while' || kind === 'for';
};

// `file` is the program's path, as perl is given it too: `__FILE__` (D255).
// `module` (step 18a): the name a file was loaded by, `Geo::Point`, when
// it is not the main file.
// `locate`: the loader's, which refuses a `use Name;` whose file is not
// there, where the line stands.
export const parse = (tokens: readonly Token[], file = '-', module?: string, locate?: (name: string, at: Pos) => unknown): Program => {
    let i = 0;
    // Step 18a (D344). The package a sub or a call stands in: the file's
    // `package` line's, or a `package NAME { }` block's; and the class or
    // role whose block is being read, which is the package there to perl.
    let pkg = 'main';
    let filePkg = false;
    let inClassNamed: string | undefined;
    // A sub's whole name: `f` of `main` is `f`, as it was.
    const whole = (name: string): string => (pkg === 'main' ? name : `${pkg}::${name}`);
    // What a call or a `\&` names (D344.3, T854, T865): a bare name is the
    // sub of the package it stands in; `main::f` is a sub of package
    // `main`, which a module may not name and a file with a `package` line
    // does not have. In a class a bare name is left for the resolver to
    // refuse (T422).
    const calls = (name: string, at: Pos): string => {
        if (name.startsWith('main::')) {
            if (module !== undefined) refuse(`${name}: a module does not name the main file's subs (D344): perl has not compiled them when the module's statements run (T850)`, at);
            if (filePkg) refuse(`${name}: this file's subs are ${pkg}'s, by its package line, and perl dies "Undefined subroutine &${name}" (T865); write ${pkg}::${name.slice(6)}`, at);
            return name;
        }
        if (name.includes('::')) return name;
        // An import (step 18d, D350) is the name's meaning from its `use` to
        // the end of the file, in every package and class of it: to perl a
        // lexical sub, which it finds before any package's.
        const imported = imports.get(name);
        if (imported !== undefined) return imported.whole;
        if (inClassNamed !== undefined) return name;
        return whole(name);
    };
    // Step 18d (D350): what this file imports, by bare name, and where its
    // `use` named it.
    const imports = new Map<string, { whole: string; pos: Pos }>();
    // A sub or a method of the file may not have an import's name: perl
    // takes `sub ok` or `method ok` below a lexical `ok` for a new body of
    // the lexical, warns `Subroutine ok redefined`, and makes no sub of the
    // package (T881).
    const notImported = (said: string, named: Token): void => {
        const imported = imports.get(named.text);
        if (imported !== undefined) refuse(`${said} ${named.text} in a file that imports ${imported.whole}: perl takes it for a new body of the import, in this file alone, and makes no ${said} of the package (D350, T881); one of them has another name`, named.pos);
    };
    // The list of a `use Name LIST;`: `qw(...)`, or plain strings with
    // commas between, in brackets or not. perl works any list out as it
    // compiles; these are the lists that need no working out.
    const importList = (mod: string): { name: string; pos: Pos }[] => {
        const found: { name: string; pos: Pos }[] = [];
        const one = (): void => {
            const t = next();
            if (t.kind === 'qw') { for (const w of t.words) found.push({ name: w, pos: t.pos }); return; }
            if (t.kind === 'str' && t.pieces === undefined && !t.bare) { found.push({ name: t.value, pos: t.pos }); return; }
            if (t.kind === 'version' || t.kind === 'num' || t.kind === 'int') refuse(`use ${mod} ${t.text}: a version of a module is not in the language (D344, T851)`, t.pos);
            refuse(`use ${mod} and ${show(t)}: the names of an import are written out, use ${mod} qw(a b); or use ${mod} 'a', 'b'; perl works any list out as it compiles, and nothing runs then here (D350)`, t.pos);
        };
        const bracket = peek().kind === '(';
        if (bracket) next();
        while (peek().kind !== (bracket ? ')' : ';')) {
            one();
            if (peek().kind !== ',') break;
            next();
        }
        const close = peek();
        if (bracket) {
            if (close.kind !== ')') refuse(`use ${mod} and ${show(close)}: the names of an import are written out, use ${mod} qw(a b); (D350)`, close.pos);
            next();
        }
        if (peek().kind !== ';') refuse(`use ${mod} and ${show(peek())}: the names of an import are written out, use ${mod} qw(a b); (D350)`, peek().pos);
        for (const f of found) {
            if (!/^[A-Za-z_][A-Za-z_0-9]*$/.test(f.name)) refuse(`use ${mod} with '${f.name}' in its list: an import is a sub's plain name (D350); a sigil, a tag or another package's name is Exporter's, which is not in the language (D19)`, f.pos);
        }
        return found;
    };
    // How many blocks of a `map` or a `grep` are open.
    let blocks = 0;
    // The lexer ends every list with `eof`, and nothing reads past it.
    const peek = (): Token => tokens[i]!;
    const next = (): Token => tokens[i++]!;
    // Whether the expression being read is an argument in a list of them,
    // with no bracket of its own round it yet: there a word operator would
    // take the rest of the list, commas and all (D51).
    let inList = false;
    // How many blocks are open, and whether a sub's is: a sub stands at
    // the top level, and a `return` in a sub (D72).
    let depth = 0;
    let inSub = false;
    // Where the statement being read begins: `$#a = N` stands there and
    // nowhere else (step 16d, D251).
    let statementAt: Pos | undefined;
    // Step 15 (D150): the `die`s and `warn`s read in each unit that names
    // a line of its own to perl (a statement, a test, a loop's header, a
    // default), the innermost last. perl's line for a unit over several
    // lines is its lexer's (T317), and for a `while`'s test the last
    // statement its block ran (T316): so a message that would carry the
    // line may not be made in either.
    const units: Expr[][] = [];
    // A message that ends in a newline written as such carries no line.
    // (Step 16d, D261: and a concatenation whose last piece does, and a
    // `sprintf` whose literal format ends in one, after its last
    // conversion; perl adds no line to either, E24-die-concat,
    // E24-die-sprintf.)
    const newlineAtEnd = (e: Expr | undefined): boolean => {
        if (e === undefined) return false;
        if (e.kind === 'str') return e.value.endsWith('\n');
        if (e.kind === 'interp') { const p = e.parts.at(-1); return p?.kind === 'str' && p.value.endsWith('\n'); }
        if (e.kind === 'binary' && e.op === '.') return newlineAtEnd(e.right);
        if (e.kind === 'listop' && e.op === 'sprintf') { const f = e.args[0]; return f?.kind === 'str' && f.value.endsWith('\n'); }
        return false;
    };
    const endsInNewline = (d: Expr): boolean => d.kind === 'listop' && newlineAtEnd(d.args.at(-1));
    // Where token `t` ends: a string may hold the ends of lines.
    const lastLine = (t: Token): number => t.pos.line + (t.text.match(/\n/g)?.length ?? 0);
    const unit = <T>(from: Pos, read: () => T, loopTest = false): T => {
        units.push([]);
        const made = read();
        const found = units.pop()!;
        const to = lastLine(tokens[i - 1]!);
        for (const d of found) {
            if (endsInNewline(d)) continue;
            const word = d.kind === 'listop' ? d.op : 'die';
            if (loopTest) refuse(`a ${word} in the test of a while or an until: perl names the line of the last statement the loop's block ran, and the message would carry it; end the message in a newline, or work the test out in the block`, d.pos);
            if (to !== from.line) refuse(`a ${word} in a statement, a test or a header over more than one line: perl names a line of its own choosing there, and the message would carry it; put it on one line, or end the message in a newline`, d.pos);
        }
        return made;
    };

    // Whether token `k + 1` is hard against token `k`, a word.
    const touching = (k: number): boolean => {
        const [a, b] = [tokens[k]!, tokens[k + 1]!];
        return b.pos.line === a.pos.line && b.pos.col === a.pos.col + a.text.length;
    };

    // `-e(2)` is a file test to perl, of a file called 2, and `5-f(2)`
    // doesn't compile: a minus hard against one letter and no more, wherever
    // it stands (T135).
    for (let k = 0; k + 1 < tokens.length; k++) {
        const [minus, word] = [tokens[k]!, tokens[k + 1]!];
        if (minus.kind === 'op' && minus.text === '-' && word.kind === 'word' && /^[lpSbctoORWXugkTBMAC]$/.test(word.text) && touching(k)) {
            refuse(`-${word.text}: a file test that is not in the language (D399); the file tests are -e -f -d -s -z -r -w -x`, minus.pos);
        }
        if (minus.kind === 'op' && minus.text === '-' && word.kind === 'word' && /^[A-Za-z]$/.test(word.text) && touching(k)) {
            refuse(`-${word.text}: a minus hard against one letter is a file test, to perl; put a blank after the minus, or brackets round what it negates`, minus.pos);
        }
    }

    // A word that could be the name of one of the program's subs: not one
    // of the language's, and not one of perl's.
    const callable = (t: Token): boolean => t.kind === 'word' && !NAMES.has(t.text) && !PERL_WORDS.has(t.text);

    // Whether a comma stands between token `from` and the `close` that
    // ends what it begins, outside any brackets of its own: a list.
    const commaAhead = (from: number, close: ')' | ';'): boolean => {
        let nested = 0;
        for (let k = from; tokens[k]!.kind !== 'eof'; k++) {
            const kind = tokens[k]!.kind;
            if (nested === 0 && (kind === close || kind === ';' || kind === '}')) return false;
            if (nested === 0 && kind === ',') return true;
            nested += kind === '(' || kind === '[' || kind === '{' ? 1 : kind === ')' || kind === ']' || kind === '}' ? -1 : 0;
            if (nested < 0) return false;
        }
        return false;
    };

    const semicolon = (): void => {
        const t = next();
        if (t.kind !== ';') unexpected(t, "';'");
    };

    // The end of a statement: its semicolon, which the last statement of
    // a block may leave out, as in perl (D75). The brace is the block's
    // to read.
    const ending = (): void => {
        if (peek().kind === '}' && depth > 0) return;
        semicolon();
    };
    const ends = (t: Token): boolean => t.kind === ';' || (t.kind === '}' && depth > 0);

    const closing = (): Token => {
        const t = next();
        return t.kind === ')' ? t : unexpected(t, "')'");
    };

    // An expression in brackets, the opening one read: inside, it is no
    // one's list.
    const bracketed = (): Expr => {
        const outer = inList;
        inList = false;
        const inner = expression(Infinity);
        inList = outer;
        closing();
        return inner;
    };

    // Expressions with commas between them, as many as there are. Each
    // may hold what binds tighter than a comma, and the word operators
    // don't: perl reads `f(1, 0 or 2)` as `f((1, 0) or 2)`.
    const list = (): Expr[] => {
        const outer = inList;
        inList = true;
        const items = [expression(COMMA_ROW)];
        while (peek().kind === ',') {
            next();
            items.push(expression(COMMA_ROW));
        }
        inList = outer;
        const t = peek();
        if (t.kind === 'op' && (infixOp(t.text)?.row ?? 0) > COMMA_ROW) {
            refuse(`'${t.text}' in a list of arguments takes the whole list for its left side, to perl: bracket what it joins`, t.pos);
        }
        return items;
    };

    // A builtin that has a value, its name just read.
    const apply = (head: Token): Expr => {
        const name = NAMES.get(head.text)!;
        const open = peek();
        if (name.kind === 'constant') {
            // `true ()` is a call to perl, and `undef (...)` the operator
            // that makes a variable undefined.
            if (open.kind === '(') refuse(`${head.text} is written without brackets`, open.pos);
            // perl takes what follows `undef` for its argument whenever it
            // can: `undef * 2` is undef of a glob called 2, and `undef +
            // 1` doesn't compile (T105). What can't be one is the end of
            // an expression, the operators that take an undef, and a
            // modifier: `$x = undef if $y;`.
            const follows = open.kind === 'op' ? infixOp(open.text)?.logic
                : open.kind === 'word' ? isModifier(open)
                : open.kind !== 'int' && open.kind !== 'num' && open.kind !== 'str' && open.kind !== 'version' && open.kind !== 'var' && open.kind !== '{' && open.kind !== 'array' && open.kind !== 'hash' && open.kind !== 'cast';
            if (name.bare && !follows) {
                refuse(`${head.text} before ${show(open)}: perl takes what follows ${head.text} for its argument; write (${head.text})`, head.pos);
            }
            // The line of the token itself, as perl has it (T665), and the
            // path the program was given by.
            if (head.text === '__LINE__') return { kind: 'int', text: String(head.pos.line), value: BigInt(head.pos.line), pos: head.pos };
            if (head.text === '__FILE__') {
                // perl's is bytes, which a program that prints it would
                // print otherwise than the language.
                if (/[^\x20-\x7e]/.test(file)) refuse('__FILE__ of a path that is not printable ASCII: perl gives its bytes', head.pos);
                return { kind: 'str', text: '__FILE__', value: file, pos: head.pos };
            }
            // `__PACKAGE__` (step 18a, T848, T854): a class's or a role's
            // name in its block, and the package's anywhere else. Before
            // `->` perl calls a method on the string (T875).
            if (head.text === '__PACKAGE__') {
                if (peek().kind === 'op' && peek().text.startsWith('->')) refuse(`__PACKAGE__->...: write the name${inClassNamed !== undefined ? ', or __CLASS__ for the class of the object' : ''}; a package has no methods (D19)`, head.pos);
                // A module with no package line is compiled in the package
                // of the `use` that first loads it (T879): the using file's,
                // when the line stands below its package line.
                if (module !== undefined && !filePkg && pkg === 'main' && inClassNamed === undefined) refuse(`__PACKAGE__ in a module with no package line: perl compiles the file in the package of the use that loads it, so the name is the using file's (T879); say package ${module}; at the top, or write the name`, head.pos);
                const value = inClassNamed ?? pkg;
                return { kind: 'str', text: '__PACKAGE__', value, pos: head.pos };
            }
            return { kind: 'constant', name: head.text, pos: head.pos };
        }
        // `time` (step 22c, D207): no argument, `time()` too.
        if (name.kind === 'term') {
            if (open.kind === '(') {
                next();
                if (peek().kind !== ')') refuse(`${head.text} takes no argument`, peek().pos);
                next();
            }
            return { kind: 'apply', name: head.text, args: [], pos: head.pos };
        }
        if (name.kind === 'unary') {
            // One of perl's named unary operators (D41). Brackets after
            // it hold its argument, whatever follows them: `length ("ab")
            // . "c"` is `2c`. Without them the argument is everything
            // that binds tighter than these operators do, which is all of
            // arithmetic and `.`: `length "ab" . "c"` is 3 (T87).
            if (open.kind === '(') {
                next();
                if (peek().kind === ')' && name.bare !== undefined) {
                    next();
                    return { kind: 'apply', name: head.text, args: [], pos: head.pos };
                }
                if (peek().kind === ')') refuse(`${head.text} needs an argument`, head.pos);
                return { kind: 'apply', name: head.text, args: [bracketed()], pos: head.pos };
            }
            const ends = open.kind === ';' || open.kind === ')' || open.kind === ',' || open.kind === '}' || open.kind === 'eof' || (open.kind === 'word' && isModifier(open));
            // `rand` and `srand` with no argument (step 22c, D207): where an
            // expression ends, and before the operators that cannot begin a
            // value, which perl reads as operators (T488); before any other
            // perl takes what follows for the argument if it can (`rand * 2`
            // is `rand(*2)`, T485).
            const operator = open.kind === '?' || (open.kind === 'op' && AFTER_BARE.has(open.text));
            if ((ends || operator) && name.bare !== undefined) return { kind: 'apply', name: head.text, args: [], pos: head.pos };
            // With nothing where its argument would be, perl's is of `$_`
            // (D330): only where the expression ends, since before an
            // operator perl may read on for an argument (`length / 2` is a
            // pattern, `int + 1` warns).
            if ((ends || open.kind === ']') && name.topic) return { kind: 'apply', name: head.text, args: [topic(head)], pos: head.pos };
            if (ends && head.text === 'sleep') refuse('sleep with no argument: perl sleeps for ever (D409); write sleep(N)', head.pos);
            if (ends) refuse(`${head.text} needs an argument`, head.pos);
            if (name.topic && (open.kind === '?' || open.kind === ':' || ((open.kind === 'op' || open.kind === 'word') && infixOp(open.text) && !prefixOp(open.text)))) {
                refuse(`${head.text} before ${show(open)}: perl may read on for its argument; write ${head.text} $_ or ${head.text}($_)`, head.pos);
            }
            if (name.bare !== undefined && (open.kind === 'op' || open.kind === 'word') && infixOp(open.text) && !prefixOp(open.text)) {
                refuse(`${head.text} before '${open.text}': perl takes what follows ${head.text} for its argument; write ${head.text}() ${open.text} ...`, head.pos);
            }
            // A pattern written `/.../` right after one: perl warns that it is
            // ambiguous (T798), and not of `m{...}` or brackets.
            if (open.kind === 'match' && open.text.startsWith('/')) refuse(`${head.text} /.../: perl warns that this is ambiguous; write ${head.text}(/.../)`, head.pos);
            const arg = expression(NAMED_UNARY_ROW);
            // `ref $r . "x"` is `ref($r . "x")` to perl, which is never a
            // reference (T242): what was meant is the other grouping.
            // (And `blessed` and `reftype`, step 17a.)
            if ((head.text === 'ref' || head.text === 'blessed' || head.text === 'reftype') && arg.kind === 'binary' && !arg.bracketed) {
                refuse(`${head.text} before '${arg.op}': perl takes all of it for ${head.text}'s argument, which is then no reference; write ${head.text}(...) ${arg.op} ...`, head.pos);
            }
            return { kind: 'apply', name: head.text, args: [arg], pos: head.pos };
        }
        if (name.kind !== 'function') return refuse(`${head.text} is a statement, and has no value`, head.pos);
        if (name.test) return fileTest(head);
        // `close $fh;` (step 21b, D283): one scalar variable with no
        // brackets, before the statement's end, a modifier or `or`. perl's
        // `close $fh || die` is `close($fh || die)`.
        // (And `closedir $dh;`, step 21c.)
        if ((head.text === 'close' || head.text === 'closedir') && open.kind === 'var') {
            const v = next();
            const after = peek();
            if (!(ends(after) || isModifier(after) || (after.kind === 'op' && after.text === 'or'))) {
                refuse(`${show(after)} after ${head.text} $${open.name}: without brackets ${head.text} takes one scalar variable, and then the statement ends, or a modifier or 'or' follows (D283); write ${head.text}(...)`, after.pos);
            }
            return { kind: 'apply', name: head.text, args: [{ kind: 'var', name: open.name, pos: v.pos }], pos: head.pos };
        }
        if (head.text === 'close' && open.kind === '(' && tokens[i + 1]!.kind === ')') refuse('close() with no file handle: to perl it closes the handle selected last, which is not in the language (D283); write close($fh)', head.pos);
        // perl takes `substr $s, 0, 1` as well: a list operator's
        // arguments without brackets, which D21 is wary of.
        if (open.kind !== '(') refuse(`${head.text} needs brackets round its arguments: ${head.text}(...)`, head.pos);
        next();
        const args = peek().kind === ')' ? [] : list();
        closing();
        const max = name.min + name.rt.length - 1 - (name.changes !== undefined ? 1 : 0);
        // `substr($s, OFFSET, LENGTH, REPLACEMENT);` (step 16d, D254): a
        // statement that begins with it and is no more than it, on a
        // scalar variable, which `simple` makes an assignment of.
        if (name.changes !== undefined && args.length === name.changes) {
            const after = peek();
            const alone = statementAt !== undefined && statementAt.line === head.pos.line && statementAt.col === head.pos.col && (ends(after) || isModifier(after));
            if (!alone) refuse(`${head.text} of ${args.length} arguments is a statement of its own here, ${head.text}($s, ...);: perl gives it a value too, which is not in the language`, head.pos);
            const target = args[0]!;
            if (target.kind !== 'var' || target.bracketed) refuse(`${head.text} of ${args.length} arguments changes its first, which is a scalar variable here: $s`, target.pos);
            return { kind: 'apply', name: head.text, args, pos: head.pos };
        }
        // perl's `unlink` and `mkdir` with nothing are of `$_`, and its
        // `unlink` of a list removes each (step 21c, D403).
        if (head.text === 'unlink' && args.length > 1) refuse("unlink of more than one name: perl removes each and gives how many went (D403); here unlink takes one file's name, so write a loop", args[1]!.pos);
        if ((head.text === 'unlink' || head.text === 'mkdir' || head.text === 'rmdir') && args.length === 0) refuse(`${head.text}() with no name: to perl it is of $_ (D403); write ${head.text}($_)`, head.pos);
        if (args.length < name.min || args.length > max) {
            refuse(`${head.text} takes ${name.min} to ${max} arguments, and here are ${args.length}`, head.pos);
        }
        return { kind: 'apply', name: head.text, args, pos: head.pos };
    };

    // `open(TARGET, MODE, PATH)`, the word just read (step 21b; D270,
    // D271): three arguments in brackets, the first `my $fh` or a scalar
    // variable, the second one of three literals. Built as the builtin
    // named for the mode, of the path and then of the target assigned its
    // handle: the path is worked out first, and the variable is given a
    // handle whether the file opens or not (T686).
    // A file test, its word just read (step 21c, D400): a named unary
    // operator whose brackets do not end its operand, to perl. `-s($f) +
    // 1` is `-s(($f) + 1)`, which is what reading on gives; it is refused
    // for what was meant. With nothing after it, of `$_` (D330).
    const fileTest = (head: Token): Expr => {
        const open = peek();
        if (ends(open) || open.kind === ')' || open.kind === ']' || open.kind === ',' || open.kind === 'eof' || isModifier(open)) {
            return { kind: 'apply', name: head.text, args: [topic(head)], pos: head.pos };
        }
        if (open.kind === '?' || open.kind === ':' || open.kind === '}' || ((open.kind === 'op' || open.kind === 'word') && infixOp(open.text) && !prefixOp(open.text))) {
            refuse(`${head.text} before ${show(open)}: perl may read on for its operand; write ${head.text} $_`, head.pos);
        }
        if (open.kind === 'match' && open.text.startsWith('/')) refuse(`${head.text} /.../: perl warns that this is ambiguous; write ${head.text}(/.../)`, head.pos);
        if (open.kind === 'word' && isFileTest(open.text)) {
            refuse(`${head.text} ${open.text}: a file test of a file test is two tests of one file, to perl (D400); write ${open.text} $f && ${head.text} $f`, open.pos);
        }
        if (open.kind === 'word' && open.text === '_') refuse(`${head.text} _: the file perl asked of last, which is not in the language (D400); name the file`, open.pos);
        const arg = expression(NAMED_UNARY_ROW);
        // `-e("a", "b")` is perl's comma operator: of the last.
        if (arg.kind === 'list') refuse(`${head.text} of a list: a file test takes one name; perl takes the last of them`, arg.pos);
        if (open.kind === '(' && arg.bracketed !== true) {
            refuse(`${head.text}(...) and more: a file test's brackets do not end its operand, to perl, which reads on (D400); put the brackets round the test, (${head.text} ...)`, head.pos);
        }
        return { kind: 'apply', name: head.text, args: [arg], pos: head.pos };
    };

    const open_ = (head: Token): Expr => {
        if (head.text === 'opendir') return opendir_(head);
        const shape = "open is written open(my $fh, MODE, PATH), or with a scalar variable for my $fh: three arguments, in brackets (D270)";
        if (peek().kind !== '(') return refuse(`open without brackets: ${shape}`, head.pos);
        next();
        const first = next();
        let target: Expr & ({ kind: 'my' } | { kind: 'var' });
        if (first.kind === 'word' && NAMES.get(first.text)?.kind === 'my') {
            const v = next();
            if (v.kind !== 'var') return refuse(`after 'my' in open, expected a scalar variable, found ${show(v)}: ${shape}`, v.pos);
            target = { kind: 'my', name: own(v), pos: first.pos };
        } else if (first.kind === 'var') {
            target = { kind: 'var', name: first.name, pos: first.pos };
        } else if (first.kind === 'word' && /^[A-Z_][A-Z0-9_]*$/.test(first.text)) {
            return refuse(`open(${first.text}, ...): a bareword file handle, which perl ${NAMES.has(first.text) ? 'keeps for its own' : 'refuses under use v5.42'} (D270); ${shape}`, first.pos);
        } else {
            return refuse(`open's first argument is my $fh or a scalar variable, and here is ${show(first)}: take the handle into a my, and store it after (D271)`, first.pos);
        }
        if (peek().kind !== ',') return refuse(`${show(peek())} after open's first argument: it is my $fh or a scalar variable alone, not an element or anything worked out (D271); ${shape}`, peek().pos);
        next();
        const mode = next();
        if (peek().kind === ')' ) {
            return refuse(`open with two arguments: perl reads the mode out of the name, by its first characters; ${shape}`, mode.pos);
        }
        // (A string with a variable in it has no value of its own.)
        if (mode.kind !== 'str' || mode.bare || !(mode.value === '<' || mode.value === '>' || mode.value === '>>')) {
            return refuse(`open's second argument is one of the literals '<', '>' and '>>', and here is ${show(mode)}: a mode with a layer, a '+', a pipe or a blank, and one worked out, are not in the language (D270)`, mode.pos);
        }
        if (peek().kind !== ',') return refuse(`${show(peek())} after open's mode: ${shape}`, peek().pos);
        next();
        const outer = inList;
        inList = true;
        const path = expression(COMMA_ROW);
        inList = outer;
        if (peek().kind === ',') return refuse(`open with more than three arguments: ${shape}`, peek().pos);
        const after = peek();
        if (after.kind === 'op' && (infixOp(after.text)?.row ?? 0) > COMMA_ROW) {
            refuse(`'${after.text}' in open's arguments takes them all for its left side, to perl: put it after the closing bracket, open(...) ${after.text} ...`, after.pos);
        }
        closing();
        const handle: Expr = { kind: 'apply', name: 'open handle', args: target.kind === 'my' ? [] : [{ kind: 'var', name: target.name, pos: target.pos }], pos: target.pos };
        // The handle first, then the name: perl has made the handle, or taken
        // the one the variable holds, before the name is worked out (step
        // 21b's independent review; T698, D287).
        return { kind: 'apply', name: `open ${mode.value}`, args: [{ kind: 'assign', op: '=', target, value: handle, pos: target.pos }, path], pos: head.pos };
    };

    // `opendir(TARGET, PATH)` (step 21c, D404): `open`'s shape less the
    // mode, and built as it is.
    const opendir_ = (head: Token): Expr => {
        const shape = 'opendir is written opendir(my $dh, PATH), or with a scalar variable for my $dh: two arguments, in brackets (D404)';
        if (peek().kind !== '(') return refuse(`opendir without brackets: ${shape}`, head.pos);
        next();
        const first = next();
        let target: Expr & ({ kind: 'my' } | { kind: 'var' });
        if (first.kind === 'word' && NAMES.get(first.text)?.kind === 'my') {
            const v = next();
            if (v.kind !== 'var') return refuse(`after 'my' in opendir, expected a scalar variable, found ${show(v)}: ${shape}`, v.pos);
            target = { kind: 'my', name: own(v), pos: first.pos };
        } else if (first.kind === 'var') {
            target = { kind: 'var', name: first.name, pos: first.pos };
        } else if (first.kind === 'word' && /^[A-Z_][A-Z0-9_]*$/.test(first.text)) {
            return refuse(`opendir(${first.text}, ...): a bareword directory handle, which is not in the language (D404); ${shape}`, first.pos);
        } else {
            return refuse(`opendir's first argument is my $dh or a scalar variable, and here is ${show(first)}: take the handle into a my, and store it after (D404)`, first.pos);
        }
        if (peek().kind !== ',') return refuse(`${show(peek())} after opendir's first argument: it is my $dh or a scalar variable alone, not an element or anything worked out (D404); ${shape}`, peek().pos);
        next();
        const outer = inList;
        inList = true;
        const path = expression(COMMA_ROW);
        inList = outer;
        if (peek().kind === ',') return refuse(`opendir with more than two arguments: ${shape}`, peek().pos);
        const after = peek();
        if (after.kind === 'op' && (infixOp(after.text)?.row ?? 0) > COMMA_ROW) {
            refuse(`'${after.text}' in opendir's arguments takes them all for its left side, to perl: put it after the closing bracket, opendir(...) ${after.text} ...`, after.pos);
        }
        closing();
        const handle: Expr = { kind: 'apply', name: 'open handle', args: target.kind === 'my' ? [] : [{ kind: 'var', name: target.name, pos: target.pos }], pos: target.pos };
        return { kind: 'apply', name: 'open dir', args: [{ kind: 'assign', op: '=', target, value: handle, pos: target.pos }, path], pos: head.pos };
    };

    // A sub's signature, or its block with none, next (D72): its
    // parameters, the closing bracket read. A sub with no signature takes
    // any number of arguments and sees none (D105): to perl they are in
    // @_, which is not in the language. That is `sub f(@)`, a slurpy
    // parameter with no name.
    const signature = (): Param[] => {
        const bare = peek().kind === '{' || bareReturns();
        const open = bare ? peek() : next();
        const params: Param[] = bare ? [{ slurpy: true, pos: open.pos }] : [];
        while (!bare && peek().kind !== ')') {
            const type = typeBefore('a parameter list of');
            const v = next();
            // A slurpy parameter, `@rest` or `@`: the last, and with
            // no default; perl compiles neither otherwise (T182).
            if (v.kind === 'array') {
                const after = peek();
                if (after.kind === 'op' && (after.text === '=' || after.text === '//=' || after.text === '||=')) refuse('a slurpy parameter has no default: perl refuses one', after.pos);
                if (after.kind !== ')') refuse(`${v.text} takes every argument that is left, so it is the last parameter: perl refuses one after it`, after.pos);
                if (type !== undefined && v.name === '') refuse(`the type ${type.name} before a parameter with no name: a type is of a variable`, type.pos);
                params.push(v.name === '' ? { slurpy: true, pos: v.pos } : { slurpy: true, rest: { kind: 'myarray', name: v.name, pos: v.pos, ...(type ? { type } : {}) }, pos: v.pos });
                continue;
            }
            // A last parameter that is a hash, `%opts` or `%` alone
            // (step 12b). tree-sitter-perl takes `:$x`, and perl
            // doesn't (T55).
            if (v.kind === 'hash') {
                const after = peek();
                if (after.kind === 'op' && (after.text === '=' || after.text === '//=' || after.text === '||=')) refuse('a slurpy parameter has no default: perl refuses one', after.pos);
                if (after.kind !== ')') refuse(`${v.text} takes every argument that is left, so it is the last parameter: perl refuses one after it`, after.pos);
                if (type !== undefined && v.name === '') refuse(`the type ${type.name} before a parameter with no name: a type is of a variable`, type.pos);
                params.push(v.name === '' ? { slurpy: true, hash: true, pos: v.pos } : { slurpy: true, hash: true, rest: { kind: 'myarray', name: v.name, hash: true, pos: v.pos, ...(type ? { type } : {}) }, pos: v.pos });
                continue;
            }
            if (v.kind !== 'var') return refuse(`a parameter is $name or, last, @name, found ${show(v)}`, v.pos);
            const assign = peek();
            if (type !== undefined && v.name === '') refuse(`the type ${type.name} before a parameter with no name: a type is of a variable`, type.pos);
            let param: Param = v.name === '' ? { pos: v.pos } : { my: { kind: 'my', name: own(v), pos: v.pos, ...(type ? { type } : {}) }, pos: v.pos };
            if (assign.kind === 'op' && (assign.text === '=' || assign.text === '//=' || assign.text === '||=')) {
                next();
                param = { ...param, op: assign.text };
                if (peek().kind !== ',' && peek().kind !== ')') {
                    const outer = inList;
                    inList = true;
                    param = { ...param, default: unit(v.pos, () => expression(COMMA_ROW)) };
                    inList = outer;
                } else if (v.name !== '') {
                    refuse(`'${assign.text}' with no default after it: perl refuses it`, assign.pos);
                }
            } else if (assign.kind === 'op') {
                refuse(`'${assign.text}' in a signature: a default is given with =, //= or ||=`, assign.pos);
            }
            params.push(param);
            const after = peek();
            if (after.kind === ',') {
                next();
                if (peek().kind === ',') refuse('two commas together in a signature', peek().pos);
            } else if (after.kind !== ')') {
                unexpected(after, "',' or ')'");
            }
        }
        if (!bare) next();
        return params;
    };

    // The items of a list as far as `end`, the opening bracket read: each
    // may hold what binds tighter than a comma, and one comma may follow
    // the last.
    const itemsTo = (end: ')' | ']' | '}'): Expr[] => {
        const outer = inList;
        inList = true;
        const items: Expr[] = [];
        while (peek().kind !== end) {
            if (peek().kind === ',') refuse("a comma with no value before it: perl leaves it out, in silence, where it doesn't refuse it", peek().pos);
            items.push(expression(COMMA_ROW));
            const t = peek();
            if (t.kind === 'op' && (infixOp(t.text)?.row ?? 0) > COMMA_ROW) {
                refuse(`'${t.text}' in a list takes the whole list for its left side, to perl: bracket what it joins`, t.pos);
            }
            if (t.kind !== ',') break;
            next();
        }
        inList = outer;
        const close = next();
        if (close.kind !== end) unexpected(close, `'${end}'`);
        return items;
    };

    // An element, `$name[index]`, the variable's token just read and the
    // square bracket next. perl takes a blank between the two, and reads
    // `$x [1]` as an element even where there is a `$x`.
    const element = (v: Token): Elem => {
        if (!touching(i - 1)) refuse(`a blank between $${v.text.slice(1)} and '[': an element is written $${v.text.slice(1)}[...]`, peek().pos);
        next();
        const outer = inList;
        inList = false;
        const index = expression(Infinity);
        inList = outer;
        const close = next();
        if (close.kind !== ']') unexpected(close, "']'");
        return { kind: 'elem', name: v.text.slice(1), index, pos: v.pos };
    };

    // An element of a hash, `$name{key}`, the variable's token just read
    // and the brace next (step 12a). The key is one expression: a word
    // alone is a string already, by the lexer. perl joins `$h{1, 2}` into
    // one key.
    const hashElement = (v: Token): Elem => {
        const open = next();
        if (peek().kind === '}') refuse(`$${v.text.slice(1)}{} has no key: perl does not compile it`, open.pos);
        const outer = inList;
        inList = false;
        const index = expression(Infinity);
        inList = outer;
        const close = next();
        if (close.kind === ',') refuse("a comma in a hash's key: perl joins the values into one key", close.pos);
        if (close.kind !== '}') unexpected(close, "'}'");
        return { kind: 'elem', name: v.text.slice(1), index, hash: true, pos: v.pos };
    };

    // One subscript of an element through a reference, its bracket next:
    // `[INDEX]`, or `{KEY}`, whose word alone is a string already, by the
    // lexer (step 13a).
    const subscript = (): { index: Expr; hash: boolean } => {
        const open = next();
        if (peek().kind === (open.kind === '{' ? '}' : ']')) refuse(open.kind === '{' ? '{} has no key: perl does not compile it' : '[] has no index: perl does not compile it', open.pos);
        const outer = inList;
        inList = false;
        const index = expression(Infinity);
        inList = outer;
        const close = next();
        if (open.kind === '{' && close.kind === ',') refuse("a comma in a hash's key: perl joins the values into one key", close.pos);
        if (close.kind !== (open.kind === '{' ? '}' : ']')) unexpected(close, open.kind === '{' ? "'}'" : "']'");
        return { index, hash: open.kind === '{' };
    };

    // What an arrow may follow (step 13a): a scalar variable, an element, a
    // call, `[ ]` and `{ }`, and brackets round one value.
    // (Step 14: and a call through a reference, a sub with no name, and
    // `__SUB__`; `\&name` in brackets, T373.)
    const arrowable = (e: Expr): boolean =>
        e.kind === 'var' || e.kind === 'elem' || e.kind === 'chain' || e.kind === 'invoke' || e.kind === 'anon' || (e.bracketed === true && e.kind !== 'list')
        || e.kind === 'callref' || e.kind === 'anonsub' || e.kind === 'cursub'
        // (Step 17a: and a method call, and `new`; D323, a class method's.)
        || e.kind === 'methcall' || e.kind === 'classcall' || e.kind === 'new';

    // A method's name, after its arrow, and its arguments (step 17a): in
    // brackets hard against the name, or none. `$o->m (1)` is perl's too,
    // and refused, as a blank before the bracket of a call through a
    // reference is.
    const methodArguments = (name: Token): Expr[] => {
        const open = peek();
        if (open.kind !== '(') return [];
        if (!touching(i - 1)) refuse(`a blank between the method's name ${name.text} and its bracket: perl takes it, and reads on; write it hard against the name, ->${name.text}(...)`, open.pos);
        return callArguments();
    };

    // The arguments of a call through a reference, its bracket next (step
    // 14): as a call by name has them (D72, T137).
    const callArguments = (): Expr[] => {
        next();
        const outer = inList;
        inList = true;
        const args: Expr[] = [];
        while (peek().kind !== ')') {
            if (peek().kind === ',') refuse("a comma with no argument before it: perl leaves it out, in silence, where it doesn't refuse it", peek().pos);
            args.push(expression(COMMA_ROW));
            const t = peek();
            if (t.kind === 'op' && (infixOp(t.text)?.row ?? 0) > COMMA_ROW) {
                refuse(`'${t.text}' in a list of arguments takes the whole list for its left side, to perl: bracket what it joins`, t.pos);
            }
            if (t.kind !== ',') break;
            next();
        }
        inList = outer;
        closing();
        return args;
    };

    // The subscripts that follow what an arrow may follow, each an element
    // through a reference (step 13a): after an arrow, and between two
    // subscripts with the arrow left out, `$a[0][1]`, as perl has it.
    // After a variable the arrow is not left out: `$r[0]` is an element of
    // `@r`, as it always was.
    const chained = (start: Expr): Expr => {
        let e = start;
        for (;;) {
            const t = peek();
            const subscripted = e.kind === 'elem' || e.kind === 'chain';
            // The whole container through a reference, and a slice through
            // one (step 13b): each ends the chain, and the lexer has refused
            // a subscript after it.
            // The scalar through a reference (step 13c): it ends the chain,
            // and the lexer has refused what may not follow it.
            if (t.kind === 'op' && t.text === '->$*' && arrowable(e)) {
                next();
                return { kind: 'sderef', head: e, pos: e.pos };
            }
            if (t.kind === 'op' && WHOLE_OPS.has(t.text) && arrowable(e)) {
                next();
                const d: Deref = { kind: 'deref', head: e, pos: e.pos };
                return t.text === '->%*' ? { ...d, hash: true } : t.text === '->$#*' ? { ...d, last: true } : d;
            }
            if (t.kind === 'op' && t.text === '->@' && arrowable(e)) {
                next();
                const open = next();
                const hash = open.kind === '{';
                const indexes = itemsTo(hash ? '}' : ']');
                if (indexes.length === 0) refuse(`a slice with no ${hash ? 'key' : 'index'}: perl refuses it`, open.pos);
                const after = peek();
                if (after.kind === '[' || after.kind === '{' || (after.kind === 'op' && after.text.startsWith('->'))) refuse('a subscript after a slice: perl takes it for an element of what the slice gives; take the slice into an array first', after.pos);
                const deref: Deref = hash ? { kind: 'deref', head: e, hash: true, pos: e.pos } : { kind: 'deref', head: e, pos: e.pos };
                return hash ? { kind: 'slice', name: '', deref, indexes, hash: true, pos: e.pos } : { kind: 'slice', name: '', deref, indexes, pos: e.pos };
            }
            // A call through a reference (step 14): after an arrow, and with
            // the arrow left out after a subscript or another such call, as
            // perl has it (T367, T374).
            const callable_ = subscripted || e.kind === 'callref';
            if ((t.kind === 'op' && t.text === '->' && tokens[i + 1]!.kind === '(' && arrowable(e)) || (callable_ && t.kind === '(')) {
                if (t.kind === '(' && !touching(i - 1)) refuse("a blank before the bracket of a call through a reference: perl takes it, and reads on; write it hard against what it calls, $h{f}(...)", t.pos);
                if (t.kind === 'op') next();
                const call: CallRef = { kind: 'callref', head: e, args: callArguments(), pos: e.pos };
                e = call;
                continue;
            }
            // A method call (step 17a; D172), `->&` a `my method`'s (T424).
            if (t.kind === 'op' && (t.text === '->' || t.text === '->&') && tokens[i + 1]!.kind === 'word' && arrowable(e)) {
                next();
                const name = next();
                const lexical = t.text === '->&';
                if (name.text.includes('::') && !(name.text.startsWith('SUPER::') && !name.text.slice(7).includes('::') && !lexical)) {
                    refuse(name.text.startsWith('next::') ? `->${name.text}: perl's next::method is not in the language (T417); $self->SUPER::m(...) says it`
                        : `->${name.text}: a method named with its class is called with no dispatch, and is not in the language (T431); $self->SUPER::m(...) calls the parent's`, name.pos);
                }
                const method = name.text.startsWith('SUPER::') ? name.text.slice(7) : name.text;
                // `$c->new(...)`, which the resolver allows on a class
                // method's first parameter alone (D323).
                if (!lexical && name.text === 'new' && e.kind === 'var' && !e.bracketed) {
                    const args = methodArguments(name);
                    e = { kind: 'new', via: e, args, pos: e.pos };
                    continue;
                }
                if (!lexical && method === 'new') refuse(`->${name.text}: new is called on a class's name (D173): NAME->new(...), or __CLASS__->new(...) in a method, or $c->new(...) on a class method's first parameter (D323)`, name.pos);
                if (!lexical && ['isa', 'can', 'DOES', 'VERSION'].includes(method)) refuse(`->${method}: the methods UNIVERSAL gives every object are not in the language (T416)${method === 'isa' ? ': the operator says it, $o isa NAME' : ''}`, name.pos);
                // The roles perl's method (T806, D333): the operator says it.
                if (!lexical && method === 'does') refuse('->does: the method the roles perl gives every object is not in the language (T806, D333): the operator says it, $o does NAME', name.pos);
                const args = methodArguments(name);
                e = name.text.startsWith('SUPER::') ? { kind: 'methcall', invocant: e, name: method, args, super: true, pos: name.pos }
                    : lexical ? { kind: 'methcall', invocant: e, name: method, args, lexical: true, pos: name.pos }
                    : { kind: 'methcall', invocant: e, name: method, args, pos: name.pos };
                continue;
            }
            if (t.kind === 'op' && t.text === '->&') refuse("'->&' after this: a call of a my method is $self->&name(...)", t.pos);
            if (e.kind === 'var' && t.kind === '(' && touching(i - 1)) refuse(`$${e.name}(...) is not perl's: a call through a reference is $${e.name}->(...)`, t.pos);
            if (e.kind === 'invoke' && t.kind === '(') refuse("a bracket after a call by name: perl does not compile name()(...) (T374); write name()->(...)", t.pos);
            if (e.kind === 'callref' && t.kind === '{' && touching(i - 1)) refuse("'{' hard after a call through a reference: perl takes it for a key of what the call gives; write the arrow, ->{...}", t.pos);
            if (t.kind === 'op' && t.text === '->') {
                if (!arrowable(e)) break;
                // (The lexer has seen that a bracket is hard after it.)
                next();
            } else if ((subscripted || e.kind === 'callref') && t.kind === '[') {
                if (!touching(i - 1)) refuse("a blank between two subscripts: perl takes it, and reads on; write them hard together, $a[0][1]", t.pos);
            } else if (subscripted && t.kind === '{' && t.subscript) {
                // (A key's brace hard after the last.)
            } else if (subscripted && t.kind === '{') {
                return refuse("a blank between a subscript and '{': perl takes it for another key; write them hard together, $h{a}{b}", t.pos);
            } else {
                break;
            }
            const { index, hash } = subscript();
            const link: Chain = hash ? { kind: 'chain', head: e, index, hash: true, pos: e.pos } : { kind: 'chain', head: e, index, pos: e.pos };
            e = link;
        }
        return e;
    };

    // `++` or `--` hard after a variable, an element or one through a
    // reference, or not: they bind tighter than anything else there is.
    // (And after the scalar through a reference, step 13c.)
    const stepAfter = (target: Expr): Expr => {
        const after = peek();
        if (after.kind !== 'op' || !stepOp(after.text) || (target.kind !== 'var' && target.kind !== 'elem' && target.kind !== 'chain' && target.kind !== 'sderef')) return target;
        next();
        return { kind: 'step', op: after.text, before: false, target, pos: after.pos };
    };

    // A slice of a hash, `@name{keys}`, the array's token just read and the
    // brace next (step 12b).
    const hashSlice = (t: { name: string; pos: Pos }): Expr & { kind: 'slice' } => {
        const open = next();
        const keys = itemsTo('}');
        // perl does not compile `@h{}`.
        if (keys.length === 0) refuse('a slice with no key: perl refuses it', open.pos);
        if (peek().kind === '{' || peek().kind === '[') refuse('a subscript after a slice: perl takes it for an element of what the slice gives; take the slice into an array first', peek().pos);
        return { kind: 'slice', name: t.name, hash: true, indexes: keys, pos: t.pos };
    };

    // The variable whose token was just read, or the element of an array
    // or a hash that it begins, and the subscripts through references that
    // follow (step 13a).
    // (Or the whole container through a reference, or a slice through one,
    // where the chain ends: step 13b.)
    const place = (v: Token): Expr => {
        const after = peek();
        if (after.kind === '[') return chained(element(v));
        if (after.kind === '{' && after.subscript) return chained(hashElement(v));
        if (after.kind === '{') refuse(`a blank between ${v.text} and '{': an element of a hash is written ${v.text}{...}`, after.pos);
        return chained({ kind: 'var', name: v.text.slice(1), pos: v.pos });
    };

    // What an array's or a hash's builtin is given, when it is no named
    // array or hash: the whole container through a reference (step 13b),
    // read as one term from the token `first`, which is put back.
    const container = (): Expr | undefined => {
        const t = peek();
        const may = t.kind === 'var' || t.kind === 'cast' || t.kind === '(' || t.kind === '[' || (t.kind === '{' && t.anon === true) || callable(t);
        return may ? primary() : undefined;
    };

    // What may follow an operator that takes one thing and was written
    // without brackets: perl reads on for the argument through anything
    // that binds tighter than a named unary operator, or does not compile
    // it (T152, T220, T225).
    const bareOperand = (head: Token, shown: string): void => {
        const after = peek();
        if (after.kind === '[' || (after.kind === 'op' && (infixOp(after.text)?.row ?? Infinity) < NAMED_UNARY_ROW)) {
            refuse(`${shown} before ${show(after)}: perl reads on for ${head.text}'s argument, or does not compile it; write ${head.text}(...)`, head.pos);
        }
    };

    // A builtin that names a hash, its word just read (step 12a).
    const hashOp = (head: Token): HashOp => {
        const name = NAMES.get(head.text)!;
        if (name.kind !== 'hashop') throw new Error('not a hash builtin');
        const op = head.text as 'keys' | 'values' | 'exists' | 'delete';
        const open = peek().kind === '(';
        if (open) next();
        const what = next();
        let made: HashOp;
        let shown: string;
        if (name.shape === 'hash') {
            // perl's `keys` and `values` take an array too, and give its
            // indexes.
            if (what.kind !== 'hash') {
                // Through a reference (step 13b): `keys $r->%*`.
                i -= 1;
                const d = container();
                if (d?.kind !== 'deref' || !d.hash) return refuse(`${head.text} names a hash, found ${show(what)}: ${head.text} %h, or ${head.text} $r->%*`, what.pos);
                made = { kind: 'hashop', op, name: '', deref: d, pos: head.pos, at: what.pos };
                shown = `${head.text} ...->%*`;
            } else {
                made = { kind: 'hashop', op, name: what.name, pos: head.pos, at: what.pos };
                shown = `${head.text} %${what.name}`;
            }
        } else {
            const brace = peek();
            // `delete @h{...}`: each key's value, in a list (step 12b).
            if (op === 'delete' && what.kind === 'array' && brace.kind === '{' && brace.subscript === true) {
                const slice = hashSlice(what);
                if (open) closing();
                else bareOperand(head, `delete @${slice.name}{...}`);
                return { kind: 'hashop', op, name: slice.name!, keys: slice.indexes, pos: head.pos, at: what.pos };
            }
            // perl's take an element of an array too.
            const element = what.kind === 'var' && (brace.kind === '[' || brace.kind === '{' || (brace.kind === 'op' && brace.text.startsWith('->'))) ? place(what) : undefined;
            if (element?.kind === 'elem' && element.hash) {
                made = { kind: 'hashop', op, name: element.name, key: element.index, pos: head.pos, at: what.pos };
                shown = `${head.text} $${element.name}{...}`;
            } else if (op === 'delete' && element?.kind === 'slice' && element.deref !== undefined && element.hash) {
                // `delete $r->@{...}` (step 13b).
                if (open) closing();
                else bareOperand(head, `delete ${what.text}->@{...}`);
                return { kind: 'hashop', op, name: '', keys: element.indexes, deref: element.deref, pos: head.pos, at: what.pos };
            } else if (element?.kind === 'chain' && element.hash) {
                // Through a reference (step 13a): `exists $r->{k}`.
                made = { kind: 'hashop', op, name: '', chain: element, pos: head.pos, at: what.pos };
                shown = `${head.text} ${what.text}...{...}`;
            } else {
                return refuse(`${head.text} takes an element of a hash, found ${show(what)}: ${head.text} $h{...}`, what.pos);
            }
        }
        if (open) {
            closing();
            if (peek().kind === '[') refuse(`'[' after ${head.text}(...): perl does not compile it; bracket the whole, (${head.text}(...))[...]`, peek().pos);
        } else {
            bareOperand(head, shown);
        }
        return made;
    };

    // A builtin that names an array, its word just read (D80).
    const arrayOp = (head: Token): Expr => {
        const name = NAMES.get(head.text)!;
        if (name.kind !== 'arrayop') throw new Error('not an array builtin');
        const open = peek().kind === '(';
        if (!open && name.shape === 'splice') refuse(`${head.text} needs brackets: ${head.text}(@a, ...)`, head.pos);
        // `scalar @a`, `scalar %h`, `scalar $r->@*` (step 16d, D250): the
        // named unary operator it is. perl's takes any expression, and
        // reads on through anything that binds tighter than it: `scalar @a
        // + 1` is `scalar(@a + 1)`. Here it takes an array or a hash and
        // nothing more, and what perl would read on through is refused.
        const bare = !open && name.shape === 'scalar';
        if (bare) {
            const t = peek();
            const may = t.kind === 'array' || t.kind === 'hash' || t.kind === 'var' || t.kind === 'cast' || (t.kind === 'word' && (t.text === 'keys' || t.text === 'values' || t.text === 'reverse' || listFn(t.text) !== undefined));
            if (!may) refuse(`scalar without brackets takes an array or a hash, found ${show(t)}: scalar @a, or scalar(...)`, t.pos);
        }
        const shut = (): void => {
            if (bare) bareOperand(head, 'scalar @a');
            else closing();
        };
        if (open) next();
        // `scalar reverse LIST` and `scalar(reverse LIST)` (step 16d,
        // D258): the list joined and its characters reversed. perl's
        // `reverse` where one value is wanted is that too, decided by its
        // context, which the language does not lean on; with `scalar` the
        // program says which it means.
        if (name.shape === 'scalar' && peek().kind === 'word' && peek().text === 'reverse') {
            const word = next();
            const of = listOp(word);
            shut();
            return { kind: 'listop', op: 'scalar reverse', args: of.kind === 'listop' ? of.args : [], pos: head.pos };
        }
        // `scalar localtime`, `scalar(gmtime($t))`, `scalar(readdir($dh))`
        // (steps 21c and 22d): the one value, where a list is wanted too.
        if (name.shape === 'scalar' && peek().kind === 'word' && listFn(peek().text) !== undefined) {
            const of = apply(next());
            shut();
            if (of.kind !== 'apply') throw new Error('a builtin that is no apply');
            return { ...of, one: true };
        }
        // `scalar(%h)`, `scalar(keys %h)` and `scalar(values %h)`: how
        // many keys the hash has (T219).
        if (name.shape === 'scalar' && (peek().kind === 'hash' || (peek().kind === 'word' && (peek().text === 'keys' || peek().text === 'values')))) {
            const first = next();
            const of: { name: string; at: Pos; deref?: Deref } = first.kind === 'hash' ? { name: first.name, at: first.pos } : hashOp(first);
            shut();
            return of.deref === undefined ? { kind: 'hashop', op: 'count', name: of.name, pos: head.pos, at: of.at } : { kind: 'hashop', op: 'count', name: '', deref: of.deref, pos: head.pos, at: of.at };
        }
        const array = peek();
        // Through a reference (step 13b): `push $r->@*, ...`, `scalar(%{ $h })`.
        const d = array.kind === 'array' ? undefined : container();
        if (d !== undefined && name.shape === 'scalar' && d.kind === 'deref' && d.hash) {
            shut();
            return { kind: 'hashop', op: 'count', name: '', deref: d, pos: head.pos, at: array.pos };
        }
        // perl's `shift` alone shifts the program's arguments, or a sub's
        // (T152); its `scalar` takes any expression.
        if (array.kind !== 'array' && (d?.kind !== 'deref' || d.hash || d.last)) return refuse(`${head.text} names an array, found ${show(array)}: ${head.text}(@a${name.shape === 'push' || name.shape === 'splice' ? ', ...' : ''}), or ${head.text}($r->@*${name.shape === 'push' || name.shape === 'splice' ? ', ...' : ''})`, array.pos);
        if (array.kind === 'array') next();
        const shownArray = array.kind === 'array' ? `@${array.name}` : '$r->@*';
        const made = (args: readonly Expr[]): Expr => (array.kind === 'array' ? { kind: 'arrayop', op: head.text, name: array.name, args, pos: head.pos, at: array.pos }
            : { kind: 'arrayop', op: head.text, name: '', args, deref: d as Deref, pos: head.pos, at: array.pos });
        if (name.shape === 'push') {
            // perl warns of a `push` with nothing to add.
            if (peek().kind !== ',') refuse(`${head.text} needs a value to add: ${head.text} ${shownArray}, ...`, peek().pos);
            next();
            if (!open) return made(list());
            const args = itemsTo(')');
            if (args.length === 0) refuse(`${head.text} needs a value to add: ${head.text} ${shownArray}, ...`, head.pos);
            return made(args);
        }
        if (name.shape === 'splice') {
            if (peek().kind !== ',') {
                closing();
                return made([]);
            }
            next();
            return made(itemsTo(')'));
        }
        if (open || bare) {
            shut();
            return made([]);
        }
        // `pop @a + 1` doesn't compile in perl, and `pop @a || 0` does
        // (T152): without its brackets, the array ends the expression.
        const after = peek();
        if (!(ends(after) || after.kind === ')' || after.kind === ',' || after.kind === ']' || after.kind === 'eof' || isModifier(after))) {
            refuse(`${head.text} ${shownArray} before ${show(after)}: perl reads on for the array, or does not compile it; write ${head.text}(${shownArray})`, head.pos);
        }
        return made([]);
    };

    // The name of a variable that is being declared: not `$_`, which perl
    // does not let a program declare (`Can't use global $_ in "my"`).
    const own = (v: Token & { kind: 'var' }): string =>
        (v.name === '_' ? refuse('$_ is not a name a program may declare: it is what a for, a map or a grep gives its block', v.pos)
        : v.name === 'a' || v.name === 'b' ? refuse(`$${v.name} is not a name a program may declare: $a and $b are the two values a sort gives its block`, v.pos)
        : v.name);

    // Step 25a (D365). A type stands before a variable where one is
    // declared, and after a signature behind the word `returns`: places
    // where perl takes a sigil or a brace and nothing else, so a word there
    // is a type and nothing is guessed. A type's name begins with a
    // capital, as a class's does (D178). Every token of one is kept, with
    // its length, for the erasure, which makes blanks of them; and a type
    // is written on one line, so that no comment stands inside it.
    const erased: { pos: Pos; length: number }[] = [];
    const isTypeWord = (t: Token | undefined): boolean => t !== undefined && t.kind === 'word' && /^[A-Z]/.test(t.text);
    const typeAnn = (): TypeAnn => {
        const name = next();
        erased.push({ pos: name.pos, length: name.text.length });
        if (peek().kind !== '[') return { name: name.text, pos: name.pos };
        const open = next();
        const inner = peek();
        if (!isTypeWord(inner)) return refuse(`${name.text}[ and ${show(inner)}: a type stands in the brackets, ${name.text}[Int]`, inner.pos);
        const arg = typeAnn();
        const close = next();
        if (close.kind !== ']') return refuse(`${name.text}[${arg.name} and ${show(close)}: one type stands in the brackets, and ']' closes them`, close.pos);
        if (open.pos.line !== name.pos.line || close.pos.line !== name.pos.line) refuse(`the type ${name.text}[...] over more than one line: a type is written on one line, so that erased it leaves every line where it was (D365, T944)`, name.pos);
        erased.push({ pos: open.pos, length: 1 }, { pos: close.pos, length: 1 });
        return { name: name.text, arg, pos: name.pos };
    };
    // The type before a variable being declared, if one is written:
    // before a scalar its own (D365), before an array or a hash what
    // each element may be (step 25b, D374). `scalarOnly`: a place that
    // declares a scalar and nothing else, a loop's variable.
    const typeBefore = (said: string, scalarOnly = false): TypeAnn | undefined => {
        if (!isTypeWord(peek())) return undefined;
        const type = typeAnn();
        const v = peek();
        if (v.kind === '(') refuse(`${said} ${type.name} (...): perl's own list of typed variables; here each variable has its type before it, my (${type.name} $a, ${type.name} $b) (D365, T945)`, v.pos);
        if (scalarOnly ? v.kind !== 'var' : v.kind !== 'var' && v.kind !== 'array' && v.kind !== 'hash') refuse(`after the type ${type.name} comes the variable it is the type of, found ${show(v)}`, v.pos);
        // (So that no comment stands between the two, and whoever reads the
        // file for its annotations reads what the parser does: D371.)
        if (v.pos.line !== type.pos.line) refuse(`the type ${type.name} on one line and ${v.text} on another: a type stands on the line of its variable (D365)`, v.pos);
        return type;
    };
    // `returns T`, after a signature or after the name of a sub that has
    // none (D365). perl takes only a brace there (T941 is why it is not
    // Perl 6's `-->` in the signature).
    const bareReturns = (): boolean => { const t = peek(); return t.kind === 'word' && t.text === 'returns' && isTypeWord(tokens[i + 1]); };
    const returnsOf = (): TypeAnn | undefined => {
        const t = peek();
        if (t.kind !== 'word' || t.text !== 'returns') return undefined;
        if (!isTypeWord(tokens[i + 1])) return refuse(`after returns comes the type of what the sub gives back, found ${show(tokens[i + 1]!)}`, tokens[i + 1]!.pos);
        next();
        erased.push({ pos: t.pos, length: t.text.length });
        return typeAnn();
    };

    // The `$_` a builtin reads when the program leaves its argument out
    // (D330), marked with the word that left it out.
    const topic = (head: Token): Var => ({ kind: 'var', name: '_', pos: head.pos, implicit: head.kind === 'match' ? 'a pattern alone' : head.kind === 'trans' ? `${head.word} alone` : head.kind === 'subst' ? 's/// alone' : `${head.text} with no argument` });

    // `split` (step 20b; D356, D357, D359), the word just read: its pattern,
    // written out, or a string; then the string to split and a limit, in
    // brackets or without. `split /.../` splits `$_`, and `split` alone is
    // awk's way, of `$_` (D330).
    const splitOf = (head: Token): Expr => {
        const bracket = peek().kind === '(' ? next() : undefined;
        const first = peek();
        const over = (t: Token): boolean => (bracket !== undefined ? t.kind === ')' : ends(t) || t.kind === ')' || t.kind === ']' || t.kind === '}' || t.kind === 'eof' || isModifier(t));
        const AWK = (): Regex => compileRegex('\\s+', head.pos, '', head.pos, true);
        let regex: Regex;
        let awk = false;
        let alone = false;
        if (over(first)) {
            regex = AWK();
            awk = true;
            alone = true;
        } else if (first.kind === 'match') {
            next();
            if (first.flags.includes('g')) refuse("/g on split's pattern: perl warns that it is meaningless there", first.flagsPos);
            regex = compileRegex(first.body, first.bodyPos, first.flags, first.flagsPos, true);
        } else if (first.kind === 'str' && first.pieces === undefined) {
            next();
            // One space is awk's way, however written (T893); a string none
            // of whose characters a pattern reads is the pattern of them;
            // any other is refused, perl taking it for a pattern (D356,
            // E24-split-dot).
            const v = first.value;
            const meta = [...v].find(c => '\\^$.|?*+()[{'.includes(c));
            if (v === ' ') {
                regex = AWK();
                awk = true;
            } else if (meta !== undefined) {
                return refuse(`a string as split's pattern with '${meta}' in it: perl reads the string as a pattern, where '${meta}' means something (D356, E24-split-dot); write the pattern, /.../`, first.pos);
            } else {
                const literal = [...v].map(c => (/^[A-Za-z0-9_]$/.test(c) ? c : `\\x{${c.codePointAt(0)!.toString(16)}}`)).join('');
                regex = compileRegex(literal, first.pos, '', first.pos, true);
            }
        } else {
            return refuse("split's pattern is written out, /.../ or m{...}, or is a string: anything else is a pattern made as the program runs, which is cut (D229, D356)", first.pos);
        }
        let subject: Expr | undefined;
        let limit: Expr | undefined;
        // perl takes a pattern or a string with more after it for one
        // expression, a pattern made as the program runs: `split "," . "",
        // $s` splits $s on what the concatenation gives.
        const after = peek();
        if (!alone && after.kind !== ',' && !over(after)) {
            refuse(`${show(after)} after split's pattern: perl takes the pattern and what follows it for one expression, a pattern made as the program runs (D229, D356); a comma, then the string`, after.pos);
        }
        if (!alone) {
            const outer = inList;
            inList = true;
            if (peek().kind === ',') {
                next();
                subject = expression(COMMA_ROW);
                if (peek().kind === ',') {
                    next();
                    limit = expression(COMMA_ROW);
                    if (peek().kind === ',') refuse('a fourth argument of split: perl does not compile it, "Too many arguments for split"', peek().pos);
                }
            }
            inList = outer;
            const t = peek();
            if (bracket === undefined && t.kind === 'op' && (infixOp(t.text)?.row ?? 0) > COMMA_ROW) {
                refuse(`'${t.text}' after split's arguments takes them for its left side, to perl: bracket them, split(...)`, t.pos);
            }
        }
        if (bracket !== undefined) {
            const close = next();
            if (close.kind !== ')') unexpected(close, "')'");
        }
        const topicOf: Var = { kind: 'var', name: '_', pos: head.pos, implicit: alone ? 'split with no argument' : 'split with no string' };
        return { kind: 'split', regex, awk, subject: subject ?? topicOf, ...(limit !== undefined ? { limit } : {}), pos: head.pos };
    };

    // A transliteration (step 20a): its lists made a table, and what it is
    // given held to what it does with it (D354, D355).
    const transOf = (subject: Expr, t: Token & { kind: 'trans' }, op: string): Expr => {
        const table = compileTrans(t.word, t.search, t.searchPos, t.replacement, t.replacementPos, t.flags, t.flagsPos);
        // `**` binds tighter than `=~`: to perl the right side is then the
        // tr of $_, raised (T918, as T561).
        if (peek().kind === 'op' && peek().text === '**') {
            refuse(`'**' after the ${t.word} of '${op}': it binds tighter, so perl works the ${t.word} on $_ and raises that (T918, T561); bracket it, (... ${op} ${t.word}/.../.../) ** ...`, peek().pos);
        }
        if (table.mode === 'change') {
            const s = subject;
            const place = s.kind === 'var' || s.kind === 'elem' || s.kind === 'chain' || s.kind === 'sderef';
            if (!place && s.kind === 'assign' && s.bracketed) {
                const target = s.target;
                if (!(target.kind === 'var' || target.kind === 'my') && !((target.kind === 'elem' || target.kind === 'chain' || target.kind === 'sderef') && s.op === '=')) {
                    refuse(`an assignment ${s.op} to ${target.kind === 'array' || target.kind === 'myarray' || target.kind === 'deref' ? 'an array or a hash' : 'an element'}, in brackets before a ${t.word} that changes it: make the assignment a statement of its own first`, s.pos);
                }
            } else if (!place) {
                refuse(`what stands left of '${op}' is no place, and this ${t.word} changes what it is given: perl does not compile it, "Can't modify" (D354); /r gives the new string, ${t.word}/.../.../r`, t.pos);
            }
        }
        return { kind: 'trans', subject, table, pos: t.pos };
    };

    // A string with a variable in it (step 11a), or a replacement's text
    // (step 20c): each piece the node it is outside a string, the text
    // between as strings.
    const interpolated = (text: string, pieces: readonly Piece[], at: Pos): Expr => {
        const index = (x: Index): Expr => {
            if (x.kind === 'var') return { kind: 'var', name: x.name, pos: x.pos };
            if (x.kind === 'group') return groupOf(x.n, x.pos);
            if (x.kind === 'range') return { kind: 'binary', op: '..', left: index(x.from), right: index(x.to), pos: x.pos };
            const whole: Expr = { kind: 'int', text: x.text, value: BigInt(x.text), pos: x.pos };
            return x.negative ? { kind: 'unary', op: '-', operand: whole, pos: x.pos } : whole;
        };
        const key = (k: Key, at: Pos): Expr => (k.kind === 'var' ? { kind: 'var', name: k.name, pos: k.pos } : k.kind === 'group' ? groupOf(k.n, k.pos) : { kind: 'str', text: k.text, value: k.text, pos: at });
        // (Step 13d: a reference's pieces are the nodes they are
        // outside a string, a chain's head within.)
        const piece = (p: Piece): Expr =>
            p.kind === 'text' ? { kind: 'str', text: '', value: p.value, pos: at }
            : p.kind === 'elem' ? { kind: 'elem', name: p.name, index: index(p.index), pos: p.pos }
            : p.kind === 'helem' ? { kind: 'elem', name: p.name, hash: true, pos: p.pos, index: key(p.key, p.pos) }
            : p.kind === 'slice' ? { kind: 'slice', name: p.name, indexes: p.indexes.map(index), pos: p.pos }
            : p.kind === 'chain' ? (p.key !== undefined ? { kind: 'chain', head: piece(p.head), index: key(p.key, p.pos), hash: true, pos: p.pos }
                : { kind: 'chain', head: piece(p.head), index: index(p.index!), pos: p.pos })
            : p.kind === 'deref' ? (p.last ? { kind: 'deref', head: piece(p.head), last: true, pos: p.pos } : { kind: 'deref', head: piece(p.head), pos: p.pos })
            : p.kind === 'sderef' ? { kind: 'sderef', head: piece(p.head), pos: p.pos }
            : p.kind === 'dslice' ? { kind: 'slice', name: '', deref: { kind: 'deref', head: piece(p.head), pos: p.pos }, indexes: p.indexes.map(index), pos: p.pos }
            // A case escape (step 16d, D256): the builtin it is, of
            // the string its pieces make.
            : p.kind === 'case' ? { kind: 'apply', name: p.op, args: [{ kind: 'interp', text, parts: p.pieces.length > 0 ? p.pieces.map(piece) : [{ kind: 'str', text: '', value: '', pos: p.pos }], pos: p.pos }], pos: p.pos }
            : p.kind === 'errno' ? { kind: 'apply', name: '$!', args: [], pos: p.pos }
            // `$1` in a replacement (step 20c, D352).
            : p.kind === 'group' ? groupOf(p.n, p.pos)
            : { kind: p.kind, name: p.name, pos: p.pos };
        return { kind: 'interp', text, parts: pieces.map(piece), pos: at };
    };

    // The groups a replacement being read may name (step 20c, D352): its
    // pattern's; undefined outside one.
    let groupsOf: number | undefined;
    const groupOf = (n: number, at: Pos): Expr => {
        if (groupsOf === undefined) throw new Error('a group outside a replacement');
        if (n > groupsOf) refuse(`$${n} in a replacement, and the pattern has ${groupsOf === 0 ? 'no group' : groupsOf === 1 ? 'one group' : `${groupsOf} groups`}: perl gives undef, and warns (T898, D352)`, at);
        return { kind: 'group', n, pos: at };
    };

    // A substitution (step 20c): its pattern compiled, its replacement read,
    // and what it is given held to what it does with it (D352 to D355).
    const substOf = (subject: Expr, t: Token & { kind: 'subst' }, op: string): Expr => {
        // `e` and `r` are the s///'s, and the rest the pattern's (the
        // lexer refuses /ee, before it reads the code).
        let r = 0;
        for (const f of t.flags) if (f === 'r' && ++r === 2) refuse('/r given twice', t.flagsPos);
        const copy = r > 0;
        const regex = compileRegex(t.body, t.bodyPos, t.flags.replaceAll('e', '').replaceAll('r', ''), t.flagsPos);
        const outer = groupsOf;
        groupsOf = regex.groups;
        let replacement: Expr;
        if (t.code) {
            // One expression (D353): perl's replacement is a block, of which
            // it keeps the last statement's value.
            if (peek().kind === 'substEnd') refuse('an /e replacement with nothing in it: perl takes it for undef, and warns (D353)', t.replacementPos);
            replacement = expression(Infinity);
            const end = next();
            if (end.kind !== 'substEnd') {
                refuse(end.kind === ';' ? "a ';' in an /e replacement: it is one expression here (D353), and perl keeps the last statement's value; work the rest out before, into a my"
                    : end.kind === ',' ? "a comma in an /e replacement: it is one expression here (D353), and perl keeps the last value; work the rest out before, into a my"
                    : 'what stands in this /e replacement is not one expression (D353)', end.pos);
            }
        } else {
            replacement = t.replacement.pieces === undefined ? { kind: 'str', text: '', value: t.replacement.value, pos: t.replacementPos } : interpolated(t.text, t.replacement.pieces, t.replacementPos);
        }
        groupsOf = outer;
        // `**` binds tighter than `=~`: to perl the right side is then the
        // s/// of $_, raised (T918, as T561).
        if (peek().kind === 'op' && peek().text === '**') {
            refuse(`'**' after the s/// of '${op}': it binds tighter, so perl works the s/// on $_ and raises that (T918, T561); bracket it, (... ${op} s/.../.../) ** ...`, peek().pos);
        }
        if (!copy) {
            const s = subject;
            const place = s.kind === 'var' || s.kind === 'elem' || s.kind === 'chain' || s.kind === 'sderef';
            if (!place && s.kind === 'assign' && s.bracketed) {
                const target = s.target;
                if (!(target.kind === 'var' || target.kind === 'my') && !((target.kind === 'elem' || target.kind === 'chain' || target.kind === 'sderef') && s.op === '=')) {
                    refuse(`an assignment ${s.op} to ${target.kind === 'array' || target.kind === 'myarray' || target.kind === 'deref' ? 'an array or a hash' : 'an element'}, in brackets before an s/// that changes it: make the assignment a statement of its own first`, s.pos);
                }
            } else if (!place) {
                refuse(`what stands left of '${op}' is no place, and this s/// changes what it is given: perl does not compile it, "Can't modify" (D354); /r gives the new string, s/.../.../r`, t.pos);
            }
        }
        return { kind: 'subst', subject, regex, replacement, code: t.code, copy, pos: t.pos };
    };

    // `map { ... } LIST` and `grep { ... } LIST`, the word just read.
    const binder = (head: Token): Expr => {
        const open = next();
        if (open.kind === '(') refuse(`${head.text} takes no brackets of its own: ${head.text} { ... } LIST, or ${head.text} EXPR, LIST`, open.pos);
        if (open.kind !== '{') {
            // `map EXPR, LIST` (D330): the expression is the block's one
            // statement. A bracket first is refused above, where perl takes
            // it for all of map's arguments (T180).
            i -= 1;
            if (ends(open) || open.kind === ')' || open.kind === ']' || open.kind === ',' || open.kind === 'eof' || isModifier(open)) refuse(`${head.text} needs an expression and a list: ${head.text} { ... } LIST, or ${head.text} EXPR, LIST`, open.pos);
            const outer = inList;
            inList = false;
            const expr = expression(COMMA_ROW);
            inList = outer;
            const comma = peek();
            if (comma.kind !== ',') refuse(`${head.text} EXPR is followed by a comma and the list: ${head.text} EXPR, LIST; or a block, ${head.text} { ... } LIST`, comma.pos);
            // `map $_ => 1, @a` maps (1, @a) to themselves, to perl: the fat
            // comma ends the expression as any comma does.
            if (comma.text === '=>') refuse(`'=>' after ${head.text}'s expression: perl takes what stands before it alone for the expression, and the rest for the list; for pairs write ${head.text} { (EXPR => ...) } LIST`, comma.pos);
            next();
            const after = peek();
            if (ends(after) || after.kind === ')' || after.kind === ']' || after.kind === 'eof' || isModifier(after)) refuse(`${head.text} needs a list after its expression`, after.pos);
            const body: Stmt[] = [{ kind: 'do', expr, pos: expr.pos }];
            return { kind: 'binder', op: head.text, var: { kind: 'my', name: '_', pos: head.pos }, body, items: list(), pos: head.pos };
        }
        const { body, items } = blockAndList(head, true);
        return { kind: 'binder', op: head.text, var: { kind: 'my', name: '_', pos: head.pos }, body, items, pos: head.pos };
    };

    // `sort LIST` and `sort { ... } LIST`, the word just read (step 10c).
    const sort = (head: Token): Expr => {
        // `sort(LIST)` and `sort({ ... } LIST)`, the bracket hard against
        // the word (step 16d, D262): perl is silent for it, and reads in
        // the brackets what it reads after a bare `sort`, so the same
        // refusals hold there (a word or a scalar first is a sub to compare
        // by: perl's `sort(l ("cab"))` sorts by `l`). With a blank before
        // the bracket perl warns, as T190 has it; and it does not compile
        // a subscript after the brackets.
        if (peek().kind === '(') {
            if (!touching(i - 1)) refuse('sort, a blank and a bracket: perl warns that it is read as a function, and the brackets hold all of its list; write sort(...) or sort LIST', peek().pos);
            next();
            if (peek().kind === ')') refuse('sort needs a list', peek().pos);
            const made = sortBody(head);
            closing();
            if (peek().kind === '[') refuse("'[' after sort(...): perl does not compile it; bracket the whole, (sort(...))[...]", peek().pos);
            return made;
        }
        return sortBody(head);
    };
    const sortBody = (head: Token): Expr => {
        const first = peek();
        if (first.kind === '{') {
            next();
            const { body, items } = blockAndList(head, false);
            return { kind: 'sort', a: { kind: 'my', name: 'a', pos: head.pos }, b: { kind: 'my', name: 'b', pos: head.pos }, body, items, pos: head.pos };
        }
        // perl takes a word first after `sort` for the name of a sub that
        // compares, with its brackets too, and `true` there for a string
        // (T189, T29); and a scalar for a sub to call (D21).
        if (first.kind === 'word' && !PERL_KEYWORDS.includes(first.text)) {
            refuse(`${first.text} first after sort: perl takes a word there for the name of a sub that compares, or for a string; put a + before it, or give sort a block`, first.pos);
        }
        // (Not with an arrow hard after it, which no sub's name has: `sort
        // $r->@*`, step 13b.)
        const arrow = tokens[i + 1]!;
        if (first.kind === 'var' && !(arrow.kind === 'op' && arrow.text.startsWith('->') && touching(i))) refuse(`${first.text} first after sort: perl takes a scalar there for a sub that compares; put a + before it, or give sort a block`, first.pos);
        if (ends(first) || first.kind === ')' || first.kind === ']' || first.kind === ',' || first.kind === 'eof' || isModifier(first)) refuse('sort needs a list', first.pos);
        return { kind: 'sort', items: list(), pos: head.pos };
    };

    // The block of a `map`, a `grep` or a `sort`, its `{` just read, and
    // the list after it. `says`: the block may end in a `say`.
    const blockAndList = (head: Token, says: boolean): { body: Stmt[]; items: Expr[] } => {
        // perl guesses whether this is a block or an anonymous hash from
        // what comes first in it (T175, T192, D21): refused where its
        // guess is the hash.
        const first = peek();
        if (first.kind === '}') refuse(`an empty block after ${head.text}: an anonymous hash, to perl`, first.pos);
        if (first.kind === '{') refuse(`'{' first in ${head.text}'s block: an anonymous hash, to perl`, first.pos);
        if ((first.kind === 'str' || first.kind === 'int' || first.kind === 'num') && tokens[i + 1]?.kind === ',') {
            refuse(`${first.text} and a comma first in ${head.text}'s block: perl takes the block for an anonymous hash, and does not compile it; put the list in brackets`, first.pos);
        }
        const outer = inList;
        inList = false;
        depth += 1;
        blocks += 1;
        const body: Stmt[] = [];
        while (peek().kind !== '}' && peek().kind !== 'eof') body.push(statement());
        blocks -= 1;
        depth -= 1;
        inList = outer;
        const close = next();
        if (close.kind !== '}') unexpected(close, "'}'");
        // The block's value is its last statement's (T176).
        const last = body.at(-1);
        // And `true` after a `say` or a `print`, as a sub's is (D70).
        if ((last?.kind !== 'do' || last.novalue) && !(says && last?.kind === 'call')) refuse(`${head.text}'s block ends in an expression, which is its value`, (last ?? close).pos);
        const after = peek();
        if (after.kind === ',') refuse(`a comma after ${head.text}'s block: perl does not compile it`, after.pos);
        if (ends(after) || after.kind === ')' || after.kind === ']' || after.kind === 'eof' || isModifier(after)) refuse(`${head.text} needs a list after its block`, after.pos);
        return { body, items: list() };
    };

    // `join` and `reverse`, the word just read: a list in brackets, or to
    // the end of the list they stand in.
    const listOp = (head: Token): Expr => {
        let args: Expr[];
        if (peek().kind === '(') {
            next();
            args = itemsTo(')');
            // perl does not compile `reverse(@x)[0]` (T168's kin).
            if (peek().kind === '[') refuse(`'[' after ${head.text}(...): perl does not compile it; bracket the whole, (${head.text}(...))[...]`, peek().pos);
        } else {
            const t = peek();
            args = ends(t) || t.kind === ')' || t.kind === ']' || t.kind === ',' || t.kind === 'eof' || isModifier(t) ? [] : list();
        }
        // `die;` and `warn;` say `Died` and `Warning: something's wrong`
        // (T300, T314).
        const empty = head.text === 'die' || head.text === 'warn';
        if (args.length === 0 && !empty) refuse(head.text === 'join' ? 'join needs a separator: join(SEP, LIST)' : `${head.text} of nothing`, head.pos);
        const made: Expr = { kind: 'listop', op: head.text, args, pos: head.pos };
        if (empty) units.at(-1)?.push(made);
        return made;
    };

    // A call of one of the program's subs, its name just read and a
    // bracket next (D21). One comma may follow the last argument, as in
    // perl; two together are one to perl, which counts the arguments
    // either side as if nothing were wrong (T137).
    const invoke = (head: Token): Expr => {
        next();
        const outer = inList;
        inList = true;
        const args: Expr[] = [];
        while (peek().kind !== ')') {
            if (peek().kind === ',') refuse("a comma with no argument before it: perl leaves it out, in silence, where it doesn't refuse it", peek().pos);
            args.push(expression(COMMA_ROW));
            const t = peek();
            if (t.kind === 'op' && (infixOp(t.text)?.row ?? 0) > COMMA_ROW) {
                refuse(`'${t.text}' in a list of arguments takes the whole list for its left side, to perl: bracket what it joins`, t.pos);
            }
            if (t.kind !== ',') break;
            next();
        }
        inList = outer;
        closing();
        return { kind: 'invoke', name: calls(head.text, head.pos), args, pos: head.pos };
    };

    // A class's name, or `__CLASS__` (`cls` undefined), and the arrow
    // after it (step 17a): `new` and its arguments (D173), or a class
    // method's name and its (D323); which names are class methods is the
    // resolver's to say.
    const classCall = (head: Token, cls: string | undefined): Expr => {
        const arrow = next();
        const shown = cls ?? '__CLASS__';
        if (arrow.text === '->&' || tokens[i]!.kind !== 'word') refuse(`${shown}${arrow.text}...: after a class's name comes ->new(...)`, arrow.pos);
        const name = next();
        if (name.text.includes('::')) refuse(`${shown}->${name.text}: a method named with its class is called with no dispatch, and is not in the language (T431)`, name.pos);
        const args = methodArguments(name);
        if (name.text !== 'new') return cls === undefined ? { kind: 'classcall', name: name.text, args, pos: name.pos } : { kind: 'classcall', cls, name: name.text, args, pos: name.pos };
        return cls === undefined ? { kind: 'new', args, pos: head.pos } : { kind: 'new', cls, args, pos: head.pos };
    };

    // A prefix operator and its operand, the operator just read: the
    // operand may hold only what binds tighter than the operator.
    const prefixed = (t: Token, row: number): Expr => {
        // `not`, the one prefix operator below the comma. In a list of
        // arguments it takes the rest of the list for its operand, to
        // perl; and a bracket straight after it is all it takes, so that
        // `not (0) || 1` is `(not 0) || 1` (T107). The first is refused,
        // and so is the second when an operator `not` would have taken
        // follows the bracket (D51).
        if (row > COMMA_ROW) {
            if (peek().kind === '(') {
                next();
                if (peek().kind === ')') refuse(`${t.text} needs an operand`, t.pos);
                const operand: Expr = { ...bracketed(), bracketed: true };
                const after = peek();
                if (after.kind === '?' || (after.kind === 'op' && (infixOp(after.text)?.row ?? Infinity) < row)) {
                    refuse(`'${after.text}' after ${t.text} (...): perl takes the brackets for all of ${t.text}'s operand; bracket the whole of it, ${t.text} ((...) ${after.text} ...), or the ${t.text} itself`, after.pos);
                }
                return { kind: 'unary', op: t.text, operand, pos: t.pos };
            }
            if (inList) refuse(`${t.text} in a list of arguments takes the rest of the list, to perl: write ${t.text}(...)`, t.pos);
        }
        return { kind: 'unary', op: t.text, operand: expression(row), pos: t.pos };
    };

    // A literal, a bracketed expression, a builtin and its arguments, or
    // a prefix operator and its operand.
    const primary = (): Expr => {
        const t = next();
        // `tr/.../.../` alone is of `$_` (step 20a, D330), and so is
        // `s/.../.../` (step 20c).
        if (t.kind === 'trans') return transOf(topic(t), t, '=~');
        if (t.kind === 'subst') return substOf(topic(t), t, '=~');
        // `split` (step 20b).
        if (t.kind === 'word' && NAMES.get(t.text)?.kind === 'split') return splitOf(t);
        // A pattern alone matches `$_` (D330, amending D234 and D85).
        if (t.kind === 'match') {
            const regex = compileRegex(t.body, t.bodyPos, t.flags, t.flagsPos);
            return { kind: 'match', subject: topic(t), regex, pos: t.pos };
        }
        // JavaScript reads `0x1F`, `0b101` and `0o17` as perl does, and a
        // decimal to the nearest double, as perl does too.
        const digits = t.text.replaceAll('_', '');
        if (t.kind === 'int') return { kind: 'int', text: t.text, value: BigInt(digits), pos: t.pos };
        if (t.kind === 'num') return { kind: 'num', text: t.text, value: Number(digits), pos: t.pos };
        if (t.kind === 'str' && t.pieces !== undefined) return interpolated(t.text, t.pieces, t.pos);
        // A group in an /e replacement's code (step 20c, D352), which
        // nothing may change (T934).
        if (t.kind === 'group') {
            const after = peek();
            const shown = t.n === 0 ? '$&' : `$${t.n}`;
            if (after.kind === 'op' && stepOp(after.text)) refuse(`${shown} is read-only: perl dies, "Modification of a read-only value attempted" (T934, D352); take the value into a my first`, after.pos);
            return groupOf(t.n, t.pos);
        }
        if (t.kind === 'str') {
            // `-word` before `=>` or alone in a hash's braces is the
            // string `-word`, to perl.
            const sign = tokens[i - 2];
            if (t.bare && sign?.kind === 'op' && prefixOp(sign.text)?.sign) {
                refuse(`'${sign.text}' before the word ${t.text}, which is a string here: perl makes one string of the two; write it in quotes`, sign.pos);
            }
            return { kind: 'str', text: t.text, value: t.value, pos: t.pos };
        }
        if (t.kind === 'hash') return { kind: 'array', name: t.name, hash: true, pos: t.pos };
        if (t.kind === 'readline') {
            // `<STDIN>` (step 21a, D211): a line, or every line where a
            // list is wanted. perl does not compile a subscript after it.
            const after = peek();
            if (after.kind === '[' || after.kind === '{' || (after.kind === 'op' && after.text === '->')) {
                refuse(`${show(after)} after ${t.text}: take the line into a my first, or the lines into an array`, after.pos);
            }
            // `<$fh>` (step 21b, D281): of the handle the variable holds.
            if (t.name !== undefined) return { kind: 'readline', handle: { kind: 'var', name: t.name, pos: { ...t.pos, col: t.pos.col + 1 } }, pos: t.pos };
            return { kind: 'readline', pos: t.pos };
        }
        if (t.kind === 'qw') {
            // `qw(a b)` is `('a', 'b')`, a bracketed list (step 16a, D122;
            // T260), and may be sliced as one.
            const items: Expr[] = t.words.map(w => ({ kind: 'str', text: `'${w}'`, value: w, pos: t.pos }));
            const inner: Expr = items.length === 1 ? { ...items[0]!, bracketed: true } : { kind: 'list', items, pos: t.pos, bracketed: true };
            if (peek().kind !== '[') return inner;
            const open = next();
            const indexes = itemsTo(']');
            if (indexes.length === 0) refuse('a slice with no index', open.pos);
            if (peek().kind === '[') refuse('an element of an element: an array of arrays is not in the language yet', peek().pos);
            return { kind: 'slice', items, indexes, pos: open.pos };
        }
        if (t.kind === '(') {
            // A list, if a comma stands in the brackets or nothing does;
            // otherwise an expression, grouped. And either may be sliced.
            const isList = peek().kind === ')' || commaAhead(i, ')');
            let inner: Expr;
            let items: readonly Expr[];
            if (isList) {
                items = itemsTo(')');
                inner = { kind: 'list', items, pos: t.pos, bracketed: true };
            } else {
                const one = bracketed();
                items = [one];
                inner = { ...one, bracketed: true };
            }
            // Brackets round one value, and an arrow (step 13a).
            if (!isList && peek().kind === 'op' && peek().text.startsWith('->')) return stepAfter(chained(inner));
            // perl does not compile `(EXPR)(...)` (T374).
            if (peek().kind === '(') refuse('a bracket after brackets: perl does not compile (...)(...) (T374); a call through a reference is (...)->(...)', peek().pos);
            if (peek().kind !== '[') return inner;
            const open = next();
            const indexes = itemsTo(']');
            if (indexes.length === 0) refuse('a slice with no index', open.pos);
            if (peek().kind === '[' || (peek().kind === 'op' && peek().text === '->')) refuse('a subscript after a slice: take the element into a my first', peek().pos);
            return { kind: 'slice', items, indexes, pos: open.pos };
        }
        if (t.kind === 'array') {
            const brace = peek();
            if (brace.kind === '{' && brace.subscript) return hashSlice(t);
            if (brace.kind === '{') refuse(`a blank between @${t.name} and '{': a slice of a hash is written @${t.name}{...}`, brace.pos);
            if (peek().kind !== '[') return { kind: 'array', name: t.name, pos: t.pos };
            if (!touching(i - 1)) refuse(`a blank between @${t.name} and '[': a slice is written @${t.name}[...]`, peek().pos);
            const open = next();
            const indexes = itemsTo(']');
            // perl does not compile `@a[]`.
            if (indexes.length === 0) refuse('a slice with no index: perl refuses it', open.pos);
            if (peek().kind === '[' || (peek().kind === 'op' && peek().text === '->')) refuse('a subscript after a slice: take the slice into an array first', peek().pos);
            return { kind: 'slice', name: t.name, indexes, pos: t.pos };
        }
        if (t.kind === 'lastindex') return { kind: 'lastindex', name: t.name, pos: t.pos };
        // `@{ EXPR }`, `%{ EXPR }`, `$#{ EXPR }` (step 13b; D108): what is
        // in the braces is one value, the reference.
        if (t.kind === 'cast') {
            next();
            const outer = inList;
            inList = false;
            const head = expression(Infinity);
            inList = outer;
            const close = next();
            if (close.kind !== '}') unexpected(close, "'}'");
            // `${ EXPR }`, the scalar through a reference (step 13c).
            if (t.text === '$') return stepAfter({ kind: 'sderef', head, pos: t.pos });
            const d: Deref = { kind: 'deref', head, pos: t.pos };
            return t.text === '%' ? { ...d, hash: true } : t.text === '$#' ? { ...d, last: true } : d;
        }
        // A variable, and `++` or `--` hard after it or not: they bind
        // tighter than anything else there is.
        if (t.kind === 'var') return stepAfter(place(t));
        if (t.kind === 'op' && stepOp(t.text)) {
            const v = next();
            // `++${ $r }` (step 13c).
            if (v.kind === 'cast' && v.text === '$') {
                i -= 1;
                const target = primary();
                if (target.kind !== 'sderef') return refuse(`'${t.text}' is for a variable or an element: ${t.text}$x`, t.pos);
                return { kind: 'step', op: t.text, before: true, target, pos: t.pos };
            }
            if (v.kind === 'group') {
                const shown = v.n === 0 ? '$&' : `$${v.n}`;
                refuse(`${shown} is read-only: perl dies, "Modification of a read-only value attempted" (T934, D352); take the value into a my first`, t.pos);
            }
            if (v.kind !== 'var') return refuse(`'${t.text}' is for a variable: ${t.text}$x`, t.pos);
            const target = place(v);
            if (target.kind !== 'var' && target.kind !== 'elem' && target.kind !== 'chain' && target.kind !== 'sderef') return refuse(`'${t.text}' is for a variable or an element: ${t.text}$x`, t.pos);
            return { kind: 'step', op: t.text, before: true, target, pos: t.pos };
        }
        // `[ LIST ]` and `{ LIST }` where a value may begin: a new array
        // and a new hash (step 13a; D113). Which brace is a hash is the
        // lexer's to say.
        if (t.kind === '[') return stepAfter(chained({ kind: 'anon', items: itemsTo(']'), pos: t.pos }));
        if (t.kind === '{' && t.anon) {
            // perl guesses between a block and a new hash for a brace
            // first in a hash's key, and first in the brackets, however
            // many, hard after `sort`, `say`, `print` or `printf`: a hash
            // when `}` is next, or a word, a whole number or a string
            // and then `=>`, or a comma if the word does not begin with
            // a small letter; anything else is a block to it, which it
            // does not compile there (T736, D304). Here the two stand
            // on one line, where perl looks past the end of a line too.
            let b = i - 2;
            const before = tokens[b];
            const inKey = before?.kind === '{' && before.subscript === true;
            while (tokens[b]?.kind === '(') b -= 1;
            const word = tokens[b];
            const kind = word?.kind === 'word' && b < i - 2 ? NAMES.get(word.text)?.kind : undefined;
            if (inKey || kind === 'statement' || kind === 'sort') {
                const [first, second] = [tokens[i]!, tokens[i + 1]];
                const term = (first.kind === 'str' && /^(?:['"q]|\w+$)/.test(first.text)) || ((first.kind === 'word' || first.kind === 'int') && /^\w+$/.test(first.text));
                const hash = first.kind === '}' || (term && second?.kind === ',' && second.pos.line === first.pos.line && (second.text === '=>' || !/^[a-z]/.test(first.text) || first.kind === 'str'));
                if (!hash) refuse(`'{' first in ${inKey ? "a hash's key" : `the brackets of ${word!.text}`}: perl guesses whether it is a block, and compiles a new hash there only when it begins with a word or a string and a comma (T736); write +{ ... }`, t.pos);
            }
            return stepAfter(chained({ kind: 'anon', items: itemsTo('}'), hash: true, pos: t.pos }));
        }
        // `\@a` and `\%h` (step 13a; D110).
        if (t.kind === 'op' && t.text === '\\') {
            const what = next();
            // `\&name` (step 14): a reference to a named sub of the
            // program's. perl takes what follows for `\(&name...)`: a call
            // and a reference to what it gives (T373).
            if (what.kind === 'op' && what.text === '&') {
                const word = next();
                if (!callable(word) || !touching(i - 2)) return refuse(`\\& before ${show(word)}: \\& takes the name of one of the program's subs, hard against it, \\&name`, what.pos);
                const after = peek();
                if (after.kind === '(' || after.kind === '[' || after.kind === '{' || (after.kind === 'op' && after.text.startsWith('->'))) {
                    refuse(`${show(after)} after \\&${word.text}: perl calls ${word.text} and takes a reference to what it gives; bracket the reference, (\\&${word.text})->(...)`, after.pos);
                }
                return { kind: 'subref', name: calls(word.text, word.pos), pos: t.pos };
            }
            const after = peek();
            const subscripted = after.kind === '[' || (after.kind === '{' && after.subscript === true) || (after.kind === 'op' && after.text.startsWith('->'));
            // `\$r->@*` and `\@{ $r }` (step 13b): the reference itself, to
            // perl, the one they are through (T840; 13b first said a list of
            // a reference to each element, which is what a slice gives).
            // And `\$r->$*` and `\${ $r }` (step 13c): the reference itself
            // is the reference.
            if ((what.kind === 'var' && after.kind === 'op' && after.text === '->$*') || (what.kind === 'cast' && what.text === '$')) {
                return refuse('\\ before a scalar through a reference: a reference to what a reference points at is cut (D110); the reference itself is the reference', t.pos);
            }
            if ((what.kind === 'var' && after.kind === 'op' && after.text === '->@') || (what.kind === 'cast' && subscripted)) {
                return refuse('\\ before a slice: perl makes a list of a reference to each element, which is cut (D110)', t.pos);
            }
            if ((what.kind === 'var' && after.kind === 'op' && WHOLE_OPS.has(after.text)) || what.kind === 'cast') {
                return refuse('\\ before a dereference of a whole array or hash: perl gives the reference itself, the one the dereference is through, and that is cut (D110, T840); the reference says it, without \\ and the dereference', t.pos);
            }
            if ((what.kind === 'array' || what.kind === 'hash') && !subscripted) {
                return { kind: 'ref', of: what.kind === 'hash' ? { kind: 'array', name: what.name, hash: true, pos: what.pos } : { kind: 'array', name: what.name, pos: what.pos }, pos: t.pos };
            }
            if (what.kind === 'array' || what.kind === 'hash') return refuse('\\ before a slice: perl makes a list of a reference to each element, which is cut (D110)', t.pos);
            if (what.kind === 'var' && subscripted) return refuse('\\ before an element: a reference to an element is cut (D110); take a reference to the array or the hash', t.pos);
            // `\$x` (step 13c): a reference to a scalar variable, which
            // lives in a cell. Which variables may be taken is the
            // resolver's to say.
            if (what.kind === 'var') return { kind: 'ref', of: { kind: 'var', name: what.name, pos: what.pos }, pos: t.pos };
            if (what.kind === '(') return refuse('\\ before a list: perl makes a list of a reference to each, which is cut (D110)', t.pos);
            return refuse(`\\ before ${show(what)}: \\ takes a named array, a named hash or a scalar variable, \\@a, \\%h or \\$x (D110)`, t.pos);
        }
        const prefix = t.kind === 'op' ? prefixOp(t.text) : undefined;
        if (prefix) return prefixed(t, prefix.row);
        if (t.kind === 'word' && NAMES.get(t.text)?.kind === 'my') {
            const type = typeBefore('my');
            const v = next();
            if (v.kind === 'array') return { kind: 'myarray', name: v.name, pos: t.pos, ...(type ? { type } : {}) };
            if (v.kind === 'hash') return { kind: 'myarray', name: v.name, hash: true, pos: t.pos, ...(type ? { type } : {}) };
            // `my ($x, undef, @rest)`: each a declaration, or a value to
            // skip.
            if (v.kind === '(') {
                const items: Expr[] = [];
                while (peek().kind !== ')') {
                    const itemType = typeBefore('my');
                    const d = next();
                    if (d.kind === 'var' && peek().kind !== '[' && peek().kind !== '{') items.push({ kind: 'my', name: own(d), pos: d.pos, ...(itemType ? { type: itemType } : {}) });
                    else if (d.kind === 'array') items.push({ kind: 'myarray', name: d.name, pos: d.pos, ...(itemType ? { type: itemType } : {}) });
                    else if (d.kind === 'hash') items.push({ kind: 'myarray', name: d.name, hash: true, pos: d.pos, ...(itemType ? { type: itemType } : {}) });
                    else if (d.kind === 'word' && d.text === 'undef') items.push({ kind: 'constant', name: 'undef', pos: d.pos });
                    else return refuse(`in my (...), expected a variable, an array, a hash or undef, found ${show(d)}`, d.pos);
                    if (peek().kind === ',') next();
                    else if (peek().kind !== ')') unexpected(peek(), "',' or ')'");
                }
                next();
                if (items.length === 0) refuse('my () declares nothing', v.pos);
                return { kind: 'list', items, my: true, pos: t.pos, bracketed: true };
            }
            if (v.kind !== 'var') return refuse(`after 'my', expected a variable, found ${show(v)}`, v.pos);
            return { kind: 'my', name: own(v), pos: t.pos, ...(type ? { type } : {}) };
        }
        const name = t.kind === 'word' ? NAMES.get(t.text) : undefined;
        if (name?.kind === 'constant' || name?.kind === 'unary' || name?.kind === 'function' || name?.kind === 'statement' || name?.kind === 'term') return apply(t);
        // `eof(STDIN)` (step 21a, D214): brackets always, and STDIN in them.
        // `eof()` is the files of @ARGV to perl, and `eof` alone the handle
        // read last (T509).
        if (name?.kind === 'eof') {
            const open = next();
            if (open.kind !== '(') return refuse(`eof is written with brackets, eof(STDIN) or eof($fh): eof alone is the handle perl read last (D214)`, t.pos);
            const h = peek();
            if (h.kind === ')') return refuse('eof() is the files named in @ARGV, or stdin, to perl, and not in the language (D214): eof(STDIN)', t.pos);
            // `eof($fh)` (step 21b, D281): of a file handle, one value.
            if (h.kind !== 'word' || NAMES.get(h.text)?.kind !== 'stdin') {
                if (h.kind === 'word' && (NAMES.get(h.text)?.kind === 'handle' || /^[A-Z][A-Z0-9_]*$/.test(h.text))) return refuse(`eof(${h.text}): eof takes STDIN, or a file handle in a variable, eof($fh) (D214, D281)`, h.pos);
                const of = expression(COMMA_ROW);
                if (peek().kind !== ')') return refuse('eof takes one file handle, eof($fh) (D281)', peek().pos);
                next();
                return { kind: 'apply', name: 'eof handle', args: [of], pos: t.pos };
            }
            next();
            if (peek().kind !== ')') return refuse('eof takes STDIN here, eof(STDIN), or one file handle, eof($fh) (D214, D281)', h.pos);
            next();
            return { kind: 'stdineof', pos: t.pos };
        }
        // A handle where a value is wanted (step 21a, D218): perl reads
        // `printf(STDOUT ...)` as a handle and a list, which the language
        // writes without the bracket.
        if (name?.kind === 'open') return open_(t);
        if (name?.kind === 'errno') return { kind: 'apply', name: t.text, args: [], pos: t.pos };
        if (name?.kind === 'handle') return refuse(`${t.text} stands right after say, print or printf, a blank between and no bracket before it: printf ${t.text} ...;`, t.pos);
        if (name?.kind === 'stdin') return refuse('STDIN is read by <STDIN>, and asked of by eof(STDIN), and stands nowhere else (D211)', t.pos);
        if (name?.kind === 'arrayop') return arrayOp(t);
        if (name?.kind === 'hashop') return hashOp(t);
        if (name?.kind === 'listop') return listOp(t);
        if (name?.kind === 'binder') return binder(t);
        if (name?.kind === 'sort') return sort(t);
        // perl takes `$done and last` and `$x ? last : next` (T120), and
        // `my $x = return 5;` (T139).
        if (name?.kind === 'jump' || name?.kind === 'return' || name?.kind === 'exit') {
            return refuse(`${t.text} is a statement, not a value: write '${t.text} if ...;' or '${t.text} unless ...;'`, t.pos);
        }
        // A sub with no name (step 14; D161): its signature, or its block
        // with none (D105), and its block, which is a sub's, `return` and
        // all, wherever it stands; then what an arrow may follow it with.
        if (name?.kind === 'sub') {
            const open = peek();
            if (open.kind === 'word' && callable(open) && !bareReturns()) refuse(`sub ${open.text} as a value: a named sub stands at the top level of the file, as a statement; a sub with no name is sub (...) { ... }`, open.pos);
                if (open.kind === ':' && tokens[i + 1]?.kind === 'word' && tokens[i + 1]!.text === 'export') refuse(':export on a sub with no name: an export is a named sub of a module (D350)', open.pos);
            if (open.kind !== '(' && open.kind !== '{' && !bareReturns()) refuse(`after sub comes its signature or its block, found ${show(open)}: a prototype or an attribute is not in the language (D165)`, open.pos);
            const params = signature();
            const returns = returnsOf();
            if (peek().kind !== '{') unexpected(peek(), returns ? "'{' after returns and its type" : "'{' after the signature");
            const outer = { inSub, blocks, inList };
            inSub = true;
            blocks = 0;
            inList = false;
            const body = block();
            ({ inSub, blocks, inList } = outer);
            const made: Expr = { kind: 'anonsub', sub: { kind: 'sub', name: '', params, body, pos: t.pos, named: t.pos, end: tokens[i - 1]!.pos, anon: true, ...(returns ? { returns } : {}) }, pos: t.pos };
            return stepAfter(chained(made));
        }
        // `__SUB__` (step 14): the sub with no name it stands in, which the
        // resolver says.
        if (name?.kind === 'cursub') {
            if (peek().kind === '(') refuse('__SUB__ is written without brackets: __SUB__->(...) calls the sub', peek().pos);
            return stepAfter(chained({ kind: 'cursub', pos: t.pos }));
        }
        // `__CLASS__` (step 17a): the object's own class, as a value, or
        // before `->new`.
        if (name?.kind === 'curclass') {
            if (peek().kind === '(') refuse('__CLASS__ is written without brackets', peek().pos);
            if (peek().kind === 'op' && peek().text === '->' && tokens[i + 1]!.kind === 'word') return stepAfter(chained(classCall(t, undefined)));
            return { kind: 'curclass', pos: t.pos };
        }
        // `NAME->new(...)` (step 17a; D173): a class's name and an arrow.
        if (t.kind === 'word' && (callable(t) || t.text.includes('::')) && peek().kind === 'op' && (peek().text === '->' || peek().text === '->&')) {
            return stepAfter(chained(classCall(t, t.text)));
        }
        // perl refuses each of these where a value stands (T315, D143).
        if (name?.kind === 'try' || name?.kind === 'catch') return refuse(`${t.text} is a statement, not a value: perl does not compile it here`, t.pos);
        if (t.kind === 'op' && NAMES.get(t.text)?.kind === 'yada') return refuse("'...' is a statement alone, which dies: perl does not compile it anywhere else", t.pos);
        if (name?.kind === 'changer') return refuse(`${t.text} is a statement here, and has no value: perl gives ${t.text === 'chomp' ? 'how many characters it took' : 'the character it took'} (D130)`, t.pos);
        // `main::f(...)` (step 17a, T422): a sub of the program's by its
        // whole name, which is how a class calls one.
        if (callable(t) || (t.text.includes('::') && t.kind === 'word')) {
            if (peek().kind === '(') return stepAfter(chained(invoke(t)));
            return refuse(`'${t.text}' is not in the language; a call of a sub of the program's has brackets: ${t.text}(...)`, t.pos);
        }
        return unexpected(t, 'a value');
    };

    // `left =~ PATTERN` and `left !~ PATTERN` (step 19; D229 to D235), the
    // operator just taken.
    const matchOf = (left: Expr, t: Token): Expr => {
        let first = left;
        while (first.kind === 'unary' && !first.bracketed && prefixOp(first.op)?.rt === undefined) first = first.operand;
        if (first.kind === 'unary' && !first.bracketed && prefixOp(first.op)?.bang) {
            refuse(`'${first.op}' before the left side of '${t.text}': perl warns of a precedence problem, and applies it first (T547); write ${first.op}(... ${t.text} ...), or (${first.op}...) ${t.text} ...`, first.pos);
        }
        // `$s !~ /a/ =~ /1/` is `!($s =~ /a/) =~ /1/` to perl, and gets the
        // same warning (T560).
        if (left.kind === 'match' && left.negate && !left.bracketed) {
            refuse(`a '!~' match on the left of '${t.text}': perl warns of a precedence problem between ! and the match (T547, T560); bracket it, (... !~ ...) ${t.text} ...`, t.pos);
        }
        const many = left.kind === 'array' || left.kind === 'myarray' || (left.kind === 'deref' && !left.last) || left.kind === 'list' || left.kind === 'slice'
            || left.kind === 'binder' || left.kind === 'sort' || (left.kind === 'hashop' && (left.op === 'keys' || left.op === 'values'));
        if (many) refuse(`${left.kind === 'list' ? 'a list' : (left as { hash?: true }).hash ? 'a hash' : 'more than one value'} on the left of '${t.text}': perl matches one value, a count or the last (T547)`, t.pos);
        const right = next();
        if (right.kind === 'trans') {
            // perl makes the change and turns its count round, and with /r
            // does not compile it (T935).
            if (t.text === '!~') refuse(`'!~' with ${right.word}: perl makes the change and gives the opposite of its count, or with /r does not compile it (T935); write !(... =~ ${right.word}/.../.../)`, t.pos);
            return transOf(left, right, t.text);
        }
        if (right.kind === 'subst') {
            if (t.text === '!~') refuse(`'!~' with s///: perl makes the change and gives the opposite of its count, or with /r does not compile it (T935, D355); write !(... =~ s/.../.../)`, t.pos);
            return substOf(left, right, t.text);
        }
        if (right.kind !== 'match') {
            return refuse(`the right side of '${t.text}' is a pattern, /.../ or m{...}: anything else is matched as a pattern made as the program runs, which is cut (D229)`, right.pos);
        }
        const regex = compileRegex(right.body, right.bodyPos, right.flags, right.flagsPos);
        // `**` binds tighter than `=~`: to perl the right side is then
        // `/.../ ** N`, the pattern matched against `$_` and that number
        // matched as a pattern made as the program runs (T561).
        if (peek().kind === 'op' && peek().text === '**') {
            refuse(`'**' after the pattern of '${t.text}': it binds tighter, so perl matches the pattern against $_ and raises that (T561); bracket the match, (... ${t.text} /.../) ** ...`, peek().pos);
        }
        if (t.text === '!~' && regex.global) refuse("/g with '!~': perl ignores it there, or goes on from where the last match left off (D233)", right.flagsPos);
        return t.text === '!~' ? { kind: 'match', subject: left, negate: true, regex, pos: t.pos } : { kind: 'match', subject: left, regex, pos: t.pos };
    };

    // Everything that binds tighter than row `limit` of the table. A row
    // that groups from the left gives its right operand only the rows
    // above it; one that groups from the right gives it its own row too.
    const expression = (limit: number): Expr => {
        let left = primary();
        for (;;) {
            const t = peek();
            // `? :` groups from the right, and what stands between the
            // two marks is bracketed by them.
            if (t.kind === '?' && TERNARY_ROW < limit) {
                next();
                const then = expression(TERNARY_ROW + 1);
                const colon = next();
                if (colon.kind !== ':') unexpected(colon, "':'");
                left = { kind: 'ternary', test: left, then, else: expression(TERNARY_ROW + 1), pos: t.pos };
                continue;
            }
            // Every arrow that may stand is taken where its left side is
            // read (step 13a).
            if (t.kind === 'op' && t.text === '->') {
                refuse("'->' after this: an arrow follows a scalar variable, an element, a call, [ ], { }, or brackets round one value", t.pos);
            }
            // `$x -e $y` is a file test to perl too, and does not run (T135).
            if (t.kind === 'word' && isFileTest(t.text)) {
                refuse(`${t.text} where an operator is wanted: a minus hard against its letter is a file test, to perl, wherever it stands (D400); put a blank after the minus`, t.pos);
            }
            const infix = t.kind === 'op' ? infixOp(t.text) : undefined;
            if (!infix || infix.row >= limit) return left;
            next();
            // `EXPR isa NAME` (step 17a): NAME a class's name, which the
            // resolver says is one. perl warns of `!$x isa P` (T115's kin).
            // `EXPR does NAME` (step 17b, D333), NAME a role's name: the same
            // row, and the same rules (T810).
            if (t.text === 'isa' || t.text === 'does') {
                const op = t.text;
                let first = left;
                while (first.kind === 'unary' && !first.bracketed && prefixOp(first.op)?.rt === undefined) first = first.operand;
                if (first.kind === 'unary' && !first.bracketed && prefixOp(first.op)?.bang) refuse(`'${first.op}' before '${op}': perl warns of a precedence problem; write ${first.op}(... ${op} ...)`, first.pos);
                const cls = next();
                if (cls.kind !== 'word' || NAMES.has(cls.text)) refuse(op === 'isa' ? `after isa comes a class's name, found ${show(cls)}: a class named by what a value holds is not in the language` : `after does comes a role's name, found ${show(cls)}: a role named by what a value holds is not in the language (D333, T806)`, cls.pos);
                left = op === 'isa' ? { kind: 'isa', left, cls: cls.text, pos: t.pos } : { kind: 'isa', left, cls: cls.text, pos: t.pos, does: true };
                if (peek().kind === 'op' && (peek().text === 'isa' || peek().text === 'does')) refuse(`'${peek().text}' after '${op}': perl does not compile it`, peek().pos);
                // What binds tighter than `isa` perl gives the name, a
                // bareword then, and a comparison of the row below it does
                // not compile beside one; read from the left either would
                // be taken here (`$o isa A - 1`, `$o isa A < 2`).
                const after = peek();
                const tighter = after.kind === 'op' ? infixOp(after.text) : undefined;
                if (tighter && tighter.row <= infix.row + 1) refuse(`'${after.text}' after ${op} and its ${op === 'isa' ? 'class' : 'role'}: perl does not compile it${op === 'does' ? ', or takes the two for the role (T810)' : ''}; write (... ${op} ${cls.text}) ${after.text} ...`, after.pos);
                continue;
            }
            // An assignment: its left side is a variable, and nothing
            // else. perl takes `($x = 5) = 7` and `(1 ? $x : $y) = 8`;
            // values flow here, and places don't (D17, D56). `($x) = 5`
            // is a list assignment to perl.
            if (infix.assign) {
                if (left.kind === 'group') {
                    const shown = left.n === 0 ? '$&' : `$${left.n}`;
                    refuse(`${shown} is read-only: perl dies, "Modification of a read-only value attempted" (T934, D352); take the value into a my first`, t.pos);
                }
                // A list assignment: brackets on the left, round a list of
                // targets or round one (`($x) = 5` is one to perl).
                // A slice on the left, of an array or of a hash, is a list
                // assignment's one target (D100).
                const slice = left.kind === 'slice' && left.name !== undefined;
                if (slice && t.text !== '=') refuse(`'${t.text}' on a slice: a slice is assigned with =`, t.pos);
                const whole = left.kind === 'deref' && !left.last;
                const single = slice || whole || left.kind === 'var' || left.kind === 'my' || left.kind === 'elem' || left.kind === 'chain' || left.kind === 'sderef' || left.kind === 'array' || left.kind === 'myarray';
                if (left.kind === 'list' || slice || (single && left.bracketed)) {
                    if (t.text !== '=') refuse(`'${t.text}' with a list on its left: a list is assigned with =`, t.pos);
                    // (One target in brackets is that target, its brackets
                    // the list's.)
                    const { bracketed: _, ...one } = left;
                    const targets: readonly Expr[] = left.kind === 'list' ? left.items : [one as Expr];
                    let value = expression(infix.row + 1);
                    // perl gives a split that is the whole of the right side,
                    // assigned to scalars alone, one more than their number
                    // for its limit when it has none, or a written 0 (T891,
                    // T919).
                    const scalars = targets.every(x => x.kind === 'var' || x.kind === 'my' || x.kind === 'elem' || x.kind === 'chain' || x.kind === 'sderef' || (x.kind === 'constant' && x.name === 'undef'));
                    // (In any number of brackets, which make a list of one.)
                    const unseen = (v: Expr): Expr | undefined => {
                        if (v.kind === 'split') return v.limit === undefined || (v.limit.kind === 'int' && v.limit.value === 0n) ? { ...v, unseen: targets.length + 1 } : undefined;
                        if (v.kind !== 'list' || v.items.length !== 1) return undefined;
                        const inner = unseen(v.items[0]!);
                        return inner === undefined ? undefined : { ...v, items: [inner] };
                    };
                    if (scalars) value = unseen(value) ?? value;
                    left = left.kind === 'list' && left.my ? { kind: 'listassign', targets, my: true, value, pos: t.pos } : { kind: 'listassign', targets, value, pos: t.pos };
                    continue;
                }
                // (And the whole container through a reference: step 13b.)
                if (left.kind === 'array' || left.kind === 'myarray' || (left.kind === 'deref' && !left.last)) {
                    // perl does not compile `@a += 1`.
                    if (t.text !== '=') refuse(`'${t.text}' on ${left.hash ? 'a hash: a hash' : 'an array: an array'} is assigned with =`, t.pos);
                    left = { kind: 'assign', op: t.text, target: left, value: expression(infix.row + 1), pos: t.pos };
                    continue;
                }
                // `$#a = N;`, `$#{ $r } = N;`, `$r->$#* = N;` (step 16d,
                // D251): a statement that makes the array that long. perl's
                // has a value, and takes every assigning operator; here it
                // is a statement alone, with `=`.
                if ((left.kind === 'lastindex' || (left.kind === 'deref' && left.last)) && !left.bracketed) {
                    const shown = left.kind === 'lastindex' ? `$#${left.name}` : '$#{...}';
                    if (t.text !== '=') refuse(`'${t.text}' on ${shown}: the last index is set with =, ${shown} = N;`, t.pos);
                    if (statementAt === undefined || statementAt.line !== left.pos.line || statementAt.col !== left.pos.col || limit !== AND_ROW) {
                        refuse(`${shown} = N is a statement of its own here: perl gives it a value, which is not in the language`, t.pos);
                    }
                    const value = expression(infix.row + 1);
                    if (left.kind === 'lastindex') {
                        left = { kind: 'arrayop', op: '$#=', name: left.name, args: [value], pos: t.pos, at: left.pos };
                    } else {
                        const { last: _, ...d } = left;
                        left = { kind: 'arrayop', op: '$#=', name: '', args: [value], deref: d, pos: t.pos, at: left.pos };
                    }
                    continue;
                }
                if (left.kind !== 'var' && left.kind !== 'my' && left.kind !== 'elem' && left.kind !== 'chain' && left.kind !== 'sderef') {
                    return refuse(`the left side of '${t.text}' is a variable, an element, an array, a hash, or a list of them in brackets`, t.pos);
                }
                left = { kind: 'assign', op: t.text, target: left, value: expression(infix.row + 1), pos: t.pos };
                continue;
            }
            // A pattern match (step 19): its left side one value (D234),
            // and its right a pattern and nothing else.
            if (t.text === '=~' || t.text === '!~') {
                left = matchOf(left, t);
                continue;
            }
            // `!$x == $y` is `(!$x) == $y`, and perl 5.42 warns of a
            // precedence problem as it compiles, unless it can fold the
            // `!` away (T115). A unary plus before the `!` doesn't hide it.
            let first = left;
            while (first.kind === 'unary' && !first.bracketed && prefixOp(first.op)?.rt === undefined) first = first.operand;
            if (PRECEDENCE[infix.row]!.assoc.startsWith('chain') && first.kind === 'unary' && !first.bracketed && prefixOp(first.op)?.bang) {
                refuse(`'${first.op}' before '${t.text}': perl warns of a precedence problem; write ${first.op}(... ${t.text} ...), or (${first.op}...) ${t.text} ...`, first.pos);
            }
            const right = expression(infix.assoc === 'right' ? infix.row + 1 : infix.row);
            // perl does not compile `2 < $o isa A`: the comparisons of the
            // row below `isa` take no `isa` beside them.
            if (right.kind === 'isa' && !right.bracketed && infix.row === infixOp('isa')!.row + 1) {
                const op = right.does ? 'does' : 'isa';
                refuse(`'${t.text}' before ${op === 'isa' ? 'an isa' : 'a does'}: perl does not compile it; write ... ${t.text} (... ${op} ${right.cls})`, right.pos);
            }
            // `$x & $y == 3` is `$x & ($y == 3)`, and perl warns `Possible
            // precedence problem on bitwise & operator` when a numeric
            // comparison, unbracketed, is either operand of `&`, `|` or
            // `^`, unless it folds the comparison away first: refused
            // with constants too (step 22b, T489).
            if (BITWISE.has(t.text)) {
                for (const side of [left, right]) {
                    if (side.kind === 'binary' && !side.bracketed && NUMERIC_COMPARISONS.has(side.op)) {
                        refuse(`'${side.op}' as an operand of '${t.text}': perl warns of a precedence problem, '${t.text}' binding more loosely; bracket the one that is meant`, side.pos);
                    }
                }
            }
            left = { kind: 'binary', op: t.text, left, right, pos: t.pos };
            if (infix.range && peek().kind === 'op' && infixOp(peek().text)?.range) {
                refuse("'..' after a range: perl does not compile a range of a range", peek().pos);
            }
            // perl chains two comparisons of one row, `1 < 5 < 3` being
            // `1 < 5 && 5 < 3`, or doesn't compile them (T33, T51, T108).
            // Read from the left they would mean something else (D50).
            const again = peek();
            if (PRECEDENCE[infix.row]!.assoc.startsWith('chain') && again.kind === 'op' && infixOp(again.text)?.row === infix.row) {
                refuse(`'${again.text}' after '${t.text}': perl chains two comparisons, or refuses them, and never reads them from the left; bracket one, or join two with &&`, again.pos);
            }
        }
    };

    // The one argument of `say` or `print`, in brackets or not (D21).
    const argument = (head: Token): Expr[] => {
        // The first word after `say`, behind any opening brackets, is a
        // file handle to perl when a blank follows it, unless perl has
        // already seen a sub of that name: `say f (1);` compiles after
        // `sub f` and not before (T136).
        let first = i;
        while (tokens[first]!.kind === '(') first += 1;
        if (callable(tokens[first]!) && tokens[first + 1]!.kind === '(' && !touching(first)) {
            const word = tokens[first]!.text;
            refuse(`a blank between ${word} and its bracket, first after ${head.text}: perl takes ${word} for a file handle unless it has seen the sub already; write ${word}(...)`, tokens[first + 1]!.pos);
        }
        const open = peek();
        // perl takes a brace first after `say` for a block that gives it a
        // file handle, and does not compile one first in its brackets
        // (D113, T254).
        if (open.kind === '{') refuse(`'{' first after ${head.text}: perl takes it for a block that gives a file handle; write +{ ... } for a new hash`, open.pos);
        if (open.kind === '(' && tokens[i + 1]!.kind === '{') refuse(`'{' first in ${head.text}(...): perl does not compile it; write +{ ... } for a new hash`, tokens[i + 1]!.pos);
        // The word operators bind more loosely than `say` does: `say 0 or
        // 2;` is `(say 0) or 2` (T106). So without brackets the argument
        // stops before one, and the statement refuses it.
        // A list, where a comma stands among the arguments: each an item.
        if (open.kind !== '(') return commaAhead(i, ';') ? list() : [expression(AND_ROW)];
        next();
        // perl's `say()` prints `$_`.
        if (peek().kind === ')') refuse(`${head.text}() with nothing to print: perl prints $_`, open.pos);
        const isList = commaAhead(i, ')');
        const inner = isList ? itemsTo(')') : [{ ...bracketed(), bracketed: true as const }];
        const after = peek();
        // To perl the brackets hold all of the arguments, and an operator
        // after them is applied to what the builtin returned: `say (1 + 2)
        // * 3;` prints 3 (T25).
        if (after.kind === 'op' || after.kind === '?') {
            refuse(`'${after.text}' after ${head.text} (...): perl takes the brackets for all of ${head.text}'s arguments; bracket the whole expression`, after.pos);
        }
        // After exactly one blank, perl looks along the line, as text,
        // for the closing bracket and what follows it, and warns `say
        // (...) interpreted as function` unless they are there (T76,
        // T100). The lexer has looked as perl does. What may follow is
        // the semicolon or a modifier, and perl wants either on the line
        // the brackets are on (T128); anything else is refused for what
        // it is, below.
        if (head.kind === 'word' && head.asFunction && (ends(after) || isModifier(after))) {
            refuse(`${head.text} (...) after one blank: perl warns unless the brackets close on this line, one in a string counting too, with ${show(after)} after them: write ${head.text}(...)`, open.pos);
        }
        return inner;
    };

    // A word operator after a statement's expression: `$x = 1 and $y =
    // 2;` is two assignments joined, to perl, and a statement here is
    // one (D56).
    const loose = (): void => {
        const after = peek();
        // `$done and last;`: the commonest of them, and the answer is an
        // `if` (T120).
        const then = tokens[i + 1];
        const thenKind = then?.kind === 'word' ? NAMES.get(then.text)?.kind : undefined;
        if (after.kind === 'op' && infixOp(after.text) && then !== undefined && (thenKind === 'jump' || thenKind === 'return')) {
            refuse(`${then.text} is a statement, not a value: write '${then.text} if ...;' or '${then.text} unless ...;'`, then.pos);
        }
        // `$x or die ...;` (D146): `die ... unless $x;` says it.
        if (after.kind === 'op' && infixOp(after.text) && then?.kind === 'word' && then.text === 'die') {
            refuse(`'${after.text} die' after a statement: a statement is not joined by a word operator here (D56); write die ... ${after.text === 'or' ? 'unless' : 'if'} ...;`, after.pos);
        }
        if (after.kind === 'op' && infixOp(after.text)) {
            refuse(`'${after.text}' after a statement joins it to what follows, to perl, which binds '${after.text}' more loosely than '=': write it as an if`, after.pos);
        }
        // `my @a = 1, 2, 3;` is `(my @a = 1), 2, 3` to perl: one element,
        // and a warning for each of the rest (T168).
        if (after.kind === ',') {
            // `map { $_ => 1 } @l`: a hash and no block, to perl, by a
            // guess (T175).
            if (blocks > 0) refuse("a comma in the block of a map, a grep or a sort: put the list in brackets, map { ($_ => 1) } ...", after.pos);
            refuse("a comma after an assignment's right side: perl takes the assignment for the first item of a list; put the list in brackets", after.pos);
        }
    };

    // `{ statements }`, the opening brace next.
    const block = (): Stmt[] => {
        const open = next();
        if (open.kind !== '{') unexpected(open, "'{'");
        depth += 1;
        const body: Stmt[] = [];
        while (peek().kind !== '}' && peek().kind !== 'eof') body.push(statement());
        depth -= 1;
        const close = next();
        if (close.kind !== '}') unexpected(close, "'}'");
        return body;
    };

    // `(test)` and a block, for `if`, `elsif` and `unless`.
    const arm = (head: Token, negate: boolean): Arm => {
        const open = next();
        if (open.kind !== '(') unexpected(open, `'(' after ${head.text}`);
        const test = unit(head.pos, bracketed);
        return negate ? { test, negate, body: block(), pos: head.pos } : { test, body: block(), pos: head.pos };
    };

    // `say`, `print`, or an expression that is a statement, as far as its
    // semicolon or a modifier.
    const simple = (): Stmt => {
        const head = peek();
        const name = head.kind === 'word' ? NAMES.get(head.text) : undefined;
        // (A class's name and an arrow begins one too, step 17a.)
        const arrow = tokens[i + 1]!;
        if (head.kind === 'word' && name === undefined && !(callable(head) && arrow.kind === '(') && !(arrow.kind === 'op' && arrow.text.startsWith('->'))) {
            return refuse(callable(head) ? `'${head.text}' is not in the language; a call of a sub of the program's has brackets: ${head.text}(...)`
                : `'${head.text}' is not in the language`, head.pos);
        }
        // `return;` and `return VALUE;` (D72). What follows the value may
        // be a modifier, and no operator: `return $v or 9;` is `(return
        // $v) or 9` to perl, which warns (T139).
        if (name?.kind === 'exit') {
            // `exit;`, `exit EXPR;`, `exit(EXPR);` (step 21a, D217): a
            // statement, its argument a named unary operator's, as perl
            // has it: `exit 2 < 3` exits 2, and perl warns (T506).
            next();
            const open = peek();
            if (ends(open) || isModifier(open)) return { kind: 'exit', pos: head.pos };
            let value: Expr;
            if (open.kind === '(') {
                next();
                value = peek().kind === ')' ? { kind: 'int', text: '0', value: 0n, pos: open.pos } : bracketed();
            } else {
                value = expression(NAMED_UNARY_ROW);
            }
            const after = peek();
            if (!ends(after) && !isModifier(after)) {
                refuse(`${show(after)} after exit's argument: exit takes only what binds more tightly than a named unary operator, and perl warns of the rest; bracket the argument, exit(...)`, after.pos);
            }
            return { kind: 'exit', value, pos: head.pos };
        }
        if (name?.kind === 'return') {
            next();
            if (!inSub) refuse(module === undefined ? "return outside a sub: perl dies there, when it gets to it" : "return outside a sub: in a module perl ends the file's statements there (T875), which the language does not do", head.pos);
            // perl's `return` in a `map` block ends the sub, and in a
            // `sort` block the comparison (T174).
            if (blocks > 0) refuse('return in the block of a map, a grep or a sort: perl ends the sub from the first two and the comparison from the third', head.pos);
            if (ends(peek()) || isModifier(peek())) return { kind: 'return', pos: head.pos };
            const value = expression(AND_ROW);
            const after = peek();
            if (after.kind === ',') refuse('a list after return is in brackets: return (..., ...);', after.pos);
            if (after.kind === 'op' && infixOp(after.text)) {
                refuse(`'${after.text}' after return's value: it binds more loosely than return does, and perl warns of it; bracket the value, return (... ${after.text} ...)`, after.pos);
            }
            return { kind: 'return', value, pos: head.pos };
        }
        if (name?.kind === 'statement') {
            next();
            // `say STDERR LIST;` (15b): the one file handle, a blank, and
            // a list that is not in brackets of its own.
            const handle = peek();
            const stderr = handle.kind === 'word' && NAMES.get(handle.text)?.kind === 'handle';
            if (handle.kind === 'word' && NAMES.get(handle.text)?.kind === 'stdin') refuse(`${head.text} STDIN: stdin is read, not written`, handle.pos);
            // `print $fh LIST;` and `print { EXPR } LIST;` (step 21b; D278):
            // the lexer has said which variable, and which brace, gives a
            // file handle. The list has no brackets of its own, as after
            // STDERR; to perl they would not hold all of it (T684).
            let to: Expr | undefined;
            if (handle.kind === 'var' && handle.handle) {
                next();
                to = { kind: 'var', name: handle.name, pos: handle.pos };
            } else if (handle.kind === '{' && handle.handle) {
                next();
                if (peek().kind === '}') refuse(`${head.text} { } with nothing in the braces: what stands there gives the file handle, ${head.text} {$fh} ...;`, handle.pos);
                const named = peek();
                if (named.kind === 'word' && (NAMES.get(named.text)?.kind === 'handle' || NAMES.get(named.text)?.kind === 'stdin')) {
                    refuse(`${head.text} {${named.text}}: ${named.text} is written without the braces, ${head.text} ${named.text} ...; in them stands what gives a file handle of the program's own (D278)`, named.pos);
                }
                to = expression(Infinity);
                const close = next();
                if (close.kind !== '}' || !close.handle) {
                    return refuse(`a brace first after ${head.text} holds one expression, which gives the file handle to write to, and here ${show(close)} follows it (D278); write +{ ... } for a new hash`, close.pos);
                }
            }
            if (to !== undefined) {
                const after = peek();
                // (perl does not compile a block that gives the handle and
                // nothing after it, D330.)
                if (ends(after) || isModifier(after)) refuse(`${head.text} to a file handle with nothing to print: perl does not compile it`, after.pos);
                if (after.kind === '(') refuse(`${head.text} to a file handle, and then (...): write the list without brackets of its own; to perl they would not hold all of it (T684)`, after.pos);
                if (after.kind === ',') refuse(`',' after the file handle: perl prints the handle itself; no comma stands between the handle and the list`, after.pos);
            }
            if (stderr) {
                next();
                const after = peek();
                if ((ends(after) || isModifier(after)) && head.text === 'printf') refuse(`${head.text} ${handle.text} with nothing to print: perl takes $_ for the format, which is a string literal here (D124)`, after.pos);
                if (after.kind === '(') refuse(`${head.text} ${handle.text} (...): write the list without brackets of its own, ${head.text} ${handle.text} ...;`, after.pos);
                if (touching(i - 2)) refuse(`${head.text}${handle.text}: a blank between ${head.text} and ${handle.text}`, handle.pos);
            }
            // The argument is missing: perl prints $_ (D330, amending D85);
            // `printf` takes it for the format, which is a literal here (D124).
            const missing = ends(peek()) || isModifier(peek());
            if (missing && head.text === 'printf') refuse('printf with no argument: perl takes $_ for the format, which is a string literal here (D124)', peek().pos);
            if (missing) {
                const args = [topic(head)];
                return stderr ? { kind: 'call', name: head.text, args, handle: handle.text, pos: head.pos } : { kind: 'call', name: head.text, args, pos: head.pos };
            }
            const args = argument(head);
            const after = peek();
            if (after.kind === ',') refuse(`',' after ${head.text}'s argument: a list is not in the language yet`, after.pos);
            if (after.kind === 'op' && infixOp(after.text)) {
                refuse(`'${after.text}' after ${head.text}'s argument: it binds more loosely than ${head.text} does, and joins what ${head.text} returns, to perl; bracket the argument, ${head.text}(... ${after.text} ...)`, after.pos);
            }
            if (to !== undefined) return { kind: 'call', name: head.text, args: [{ kind: 'apply', name: 'print handle', args: [to], pos: to.pos }, ...args], to: true, pos: head.pos };
            return stderr ? { kind: 'call', name: head.text, args, handle: handle.text, pos: head.pos } : { kind: 'call', name: head.text, args, pos: head.pos };
        }
        if (name?.kind === 'changer') {
            // `chomp($x);` and `chop $x;` (step 16c, D130): `$x` assigned
            // what is made of it, in a block of its own, so that it is no
            // sub's value and no block's: perl's would be a count or the
            // character taken.
            next();
            const open = peek().kind === '(' ? next() : undefined;
            // `chomp(my $x = EXPR);` and `chomp($x = EXPR);` (step 21a,
            // D219): the assignment, and then the chomp of the variable.
            const first = peek();
            const declares = first.kind === 'word' && NAMES.get(first.text)?.kind === 'my';
            if (open !== undefined && head.text === 'chomp' && (declares || (first.kind === 'var' && tokens[i + 1]?.kind === 'op' && tokens[i + 1]!.text === '='))) {
                const assigned = expression(COMMA_ROW);
                if (assigned.kind !== 'assign' || assigned.op !== '=' || (assigned.target.kind !== 'my' && assigned.target.kind !== 'var')) {
                    return refuse(`${head.text}(...) takes one scalar variable, or the assignment of one, ${head.text}(my $x = ...) (D219)`, first.pos);
                }
                if (next().kind !== ')') return refuse(`${head.text}(...) takes one scalar variable, or the assignment of one, ${head.text}(my $x = ...) (D219)`, first.pos);
                // The variable assigned what the chomp makes of the value:
                // one statement, so that a `my` is the enclosing block's.
                // And no value, as `chomp($x);` is none (D130, T522).
                return { kind: 'do', expr: { ...assigned, value: { kind: 'apply', name: head.text, args: [assigned.value], pos: head.pos } }, novalue: true, pos: head.pos };
            }
            const v = next();
            const one = `${head.text} takes one scalar variable here, ${head.text}($x): its value, an array, a hash, an element and $_ are not in the language (D130)`;
            if (v.kind !== 'var') return refuse(one, v.pos);
            if (v.name === '_' || peek().kind === '[' || peek().kind === '{') refuse(one, v.pos);
            if (open !== undefined && next().kind !== ')') refuse(one, v.pos);
            const target: Expr = { kind: 'var', name: v.name, pos: v.pos };
            const change: Stmt = { kind: 'do', expr: { kind: 'assign', op: '=', target: { kind: 'var', name: v.name, pos: v.pos }, value: { kind: 'apply', name: head.text, args: [target], pos: head.pos }, pos: head.pos }, pos: head.pos };
            return { kind: 'block', body: [change], pos: head.pos };
        }
        // `undef $x;`, `undef @a;`, `undef %h;`, `undef $a[0];` and
        // through a reference (step 16d, D252): the assignment of undef, or
        // of an empty list to an array or a hash, which is what perl does,
        // in a block of its own so that it is no sub's value; and so every
        // rule about an assignment holds of it. perl's `undef @a[0, 1]`
        // makes only the last element undef.
        if (head.kind === 'word' && head.text === 'undef') {
            const at = tokens[i + 1]!;
            const inside = at.kind === '(' ? tokens[i + 2]! : at;
            if (inside.kind === 'var' || inside.kind === 'array' || inside.kind === 'hash' || inside.kind === 'cast') {
                next();
                const open = peek().kind === '(' ? next() : undefined;
                const target = primary();
                if (open !== undefined) closing();
                const whole = target.kind === 'array' || (target.kind === 'deref' && !target.last);
                const one = target.kind === 'var' || target.kind === 'elem' || target.kind === 'chain' || target.kind === 'sderef';
                if (!whole && !one) return refuse(`undef takes a scalar variable, an element, an array or a hash here, found ${target.kind === 'slice' ? 'a slice: perl makes only its last element undef' : 'something else'}`, inside.pos);
                const after = peek();
                if (!ends(after) && !isModifier(after)) refuse(`undef ... is a statement of its own here: perl gives it a value, which is not in the language; found ${show(after)} after it`, after.pos);
                const value: Expr = whole ? { kind: 'list', items: [], pos: head.pos } : { kind: 'constant', name: 'undef', pos: head.pos };
                const change: Stmt = { kind: 'do', expr: { kind: 'assign', op: '=', target: target as Var | Elem | Chain | Sderef | ArrayVar | Deref, value, pos: head.pos }, pos: head.pos };
                return { kind: 'block', body: [change], pos: head.pos };
            }
        }
        if (name?.kind === 'elsif' || name?.kind === 'else') return refuse(`${head.text} without an if before it`, head.pos);
        // `last;`, `next NAME;`, and nothing else after either but an
        // `if` or `unless`: to perl what follows is an expression that
        // names a label, and `last + 1;` dies looking for a loop called
        // 1 (T120).
        if (name?.kind === 'jump') {
            next();
            const word = peek();
            const label: Label | undefined = word.kind === 'word' && isLabel(word.text) ? { name: next().text, pos: word.pos } : undefined;
            const after = peek();
            if (!ends(after) && !(after.kind === 'word' && NAMES.get(after.text)?.kind === 'if')) {
                refuse(`after '${head.text}' comes ';', a label in capitals, or an if or unless: perl takes anything else for an expression that names a label`, after.pos);
            }
            return label === undefined ? { kind: 'jump', name: head.text, pos: head.pos } : { kind: 'jump', name: head.text, label, pos: head.pos };
        }
        if (head.kind === ';' || head.kind === '}' || head.kind === ')' || head.kind === 'eof') return unexpected(next(), 'a statement');
        // In the block of a `map` or a `grep` the last statement is the
        // block's value, and may be two joined by a word operator (`$a
        // <=> $b or $a cmp $b`); one that is not the last only has a
        // value, and the checker refuses it.
        const outer = statementAt;
        statementAt = blocks > 0 ? undefined : head.pos;
        const expr = expression(blocks > 0 ? Infinity : AND_ROW);
        // After `open(...)` or `close(...)` as a statement (step 21b, D274),
        // what may follow is D260's: `or die LIST`, `or return`, `or last`,
        // `or next`, or `and` with one of them.
        const opens = expr.kind === 'apply' && (expr.name.startsWith('open ') || expr.name === 'close') && !expr.bracketed;
        const d260 = (peek().kind === 'op' && (peek().text === 'or' || peek().text === 'and') && tokens[i + 1]?.kind === 'word'
            && (tokens[i + 1]!.text === 'die' || NAMES.get(tokens[i + 1]!.text)?.kind === 'return' || NAMES.get(tokens[i + 1]!.text)?.kind === 'jump'));
        if (blocks === 0 && opens && peek().kind === 'op' && infixOp(peek().text) && !d260) {
            refuse(`'${peek().text}' after ${expr.kind === 'apply' && expr.name === 'close' ? 'close' : 'open'}(...): what may follow it as a statement is 'or die ...', 'or return', 'or last' or 'or next' (D274, D260); for anything else, test it with an if or an unless`, peek().pos);
        }
        statementAt = outer;
        // `EXPR or die LIST;`, `EXPR and return ...;`, `or last`, `or next`
        // (D260): to perl the expression, then the statement after the
        // word if its value is false (`or`) or true (`and`), which is
        // `STATEMENT unless EXPR;`, written the other way round. A `my` on
        // the left is declared for what follows, as perl has it. Anything
        // else after the word is two statements joined, refused below.
        const word = peek();
        const then = tokens[i + 1];
        const thenName = then?.kind === 'word' ? NAMES.get(then.text) : undefined;
        if (blocks === 0 && word.kind === 'op' && (word.text === 'or' || word.text === 'and') && then !== undefined
            && ((then.kind === 'word' && then.text === 'die') || thenName?.kind === 'return' || thenName?.kind === 'jump')) {
            if (expr.kind === 'listassign' || (expr.kind === 'assign' && (expr.target.kind === 'array' || expr.target.kind === 'myarray' || expr.target.kind === 'deref'))) {
                refuse(`'${word.text} ${then.text}' after an assignment of a list: perl tests the count of its right side; test what was assigned in a statement of its own`, word.pos);
            }
            // `$#a = N or die` (T676): a statement alone (D251), and perl
            // warns `Found = in conditional` where N is a constant.
            if (expr.kind === 'arrayop' && expr.op === '$#=') {
                refuse(`'${word.text} ${then.text}' after $#a = N: setting an array's last index is a statement alone (D251); test the array in a statement of its own`, word.pos);
            }
            next();
            const rhs = simple();
            const after = peek();
            if (!ends(after)) refuse(`${show(after)} after '${word.text} ${then.text} ...': a statement joined by ${word.text} ends there here; write it as two statements, or with an if`, after.pos);
            const arm: Arm = word.text === 'or' ? { test: expr, negate: true, body: [rhs], pos: word.pos } : { test: expr, body: [rhs], pos: word.pos };
            return { kind: 'if', arms: [arm], modifier: true, joined: true, pos: head.pos };
        }
        loose();
        // `$#a = N;` (D251) in a block of its own, so that it is no sub's
        // value: perl's would be N.
        if (expr.kind === 'arrayop' && expr.op === '$#=') return { kind: 'block', body: [{ kind: 'do', expr, pos: head.pos }], pos: head.pos };
        // `substr($s, ...)` of four (D254): `$s` assigned the string it
        // makes, in a block of its own, so that every rule about an
        // assignment holds and it is no sub's value: perl's would be the
        // piece taken out.
        const fn = expr.kind === 'apply' ? NAMES.get(expr.name) : undefined;
        if (expr.kind === 'apply' && fn?.kind === 'function' && fn.changes === expr.args.length) {
            const v = expr.args[0] as Var;
            const change: Stmt = { kind: 'do', expr: { kind: 'assign', op: '=', target: { kind: 'var', name: v.name, pos: v.pos }, value: expr, pos: head.pos }, pos: head.pos };
            return { kind: 'block', body: [change], pos: head.pos };
        }
        return { kind: 'do', expr, pos: head.pos };
    };

    // The expressions of the first or the third part of a `for`, with
    // commas between them (D60), as far as `end`.
    const part = (end: ';' | ')'): Expr[] => {
        const items: Expr[] = [];
        while (peek().kind !== end) {
            if (items.length > 0) {
                const comma = next();
                if (comma.kind !== ',') unexpected(comma, `',' or '${end}'`);
            }
            items.push(expression(COMMA_ROW));
            const after = peek();
            if (after.kind === 'op' && infixOp(after.text)) {
                refuse(`'${after.text}' in a part of a for joins the parts on either side of it, to perl: bracket what it joins`, after.pos);
            }
        }
        next();
        return items;
    };

    // `while (T) { }`, `until (T) { }` and `for (F; T; E) { }`, the word
    // next, under a label or not.
    const loop = (label: Label | undefined): Stmt => {
        const head = next();
        const name = NAMES.get(head.text);
        const open = next();
        // `for my $x (LIST) { }`, a loop over a list (step 9b).
        if (name?.kind === 'for' && open.kind === 'word' && NAMES.get(open.text)?.kind === 'my') {
            const type = typeBefore(`${head.text} my`, true);
            const v = next();
            if (v.kind === '(') refuse(`${head.text} my (...) takes a list several values at a time, which is not in the language`, v.pos);
            if (v.kind !== 'var') return refuse(`after '${head.text} my', expected a variable, found ${show(v)}`, v.pos);
            const paren = next();
            if (paren.kind !== '(') unexpected(paren, `'(' after ${head.text} my $${v.name}`);
            // perl does not compile it (T155).
            if (peek().kind === ')') refuse(`${head.text} my $${v.name} () is a loop over nothing, and perl does not compile it`, paren.pos);
            const items = unit(head.pos, () => itemsTo(')'));
            const body = block();
            return { kind: 'foreach', var: { kind: 'my', name: own(v), pos: open.pos, ...(type ? { type } : {}) }, items, body, pos: head.pos, ...(label ? { label } : {}) };
        }
        if (open.kind !== '(') {
            // perl makes a variable from outside the loop's own while it
            // runs, and gives it back after.
            if (name?.kind === 'for' && open.kind === 'var') refuse(`${head.text} $${open.name} (...) borrows a variable from outside the loop: ${head.text} my $${open.name} (...)`, open.pos);
            unexpected(open, `'(' after ${head.text}`);
        }
        if (name?.kind === 'while') {
            // `while ()` is `while (1)` to perl, and `until ()` nothing (T123).
            if (peek().kind === ')' && !name.until) refuse("while () is while (1), to perl: say that, or for (;;)", open.pos);
            const test = unit(head.pos, bracketed, true);
            const body = block();
            return { kind: 'while', test, body, pos: head.pos, ...(name.until ? { negate: true as const } : {}), ...(label ? { label } : {}) };
        }
        // A `for` with no `;` in its brackets is a loop over a list.
        // (A `;` in the block of a `map` or a `grep` in a part is the
        // block's.)
        let depth = 0;
        let braces = 0;
        let semicolons = 0;
        for (let j = i; tokens[j]!.kind !== 'eof' && depth >= 0; j++) {
            const kind = tokens[j]!.kind;
            depth += kind === '(' ? 1 : kind === ')' ? -1 : 0;
            braces += kind === '{' ? 1 : kind === '}' ? -1 : 0;
            if (kind === ';' && depth === 0 && braces === 0) semicolons += 1;
        }
        if (semicolons === 0) {
            // `for (LIST) { }`: a loop over a list, with `$_` (step 10b).
            if (peek().kind === ')') refuse(`${head.text} () is a loop over nothing, and perl does not compile it`, open.pos);
            const items = unit(head.pos, () => itemsTo(')'));
            const body = block();
            return { kind: 'foreach', var: { kind: 'my', name: '_', pos: head.pos }, items, body, pos: head.pos, ...(label ? { label } : {}) };
        }
        // To perl `foreach` is `for`, with three parts too (T122).
        if (name?.kind === 'for' && name.each) refuse('foreach is the loop over a list here, foreach my $x (...): the loop of three parts is spelled for', head.pos);
        const [first, test, each] = unit(head.pos, (): [Expr[], Expr | undefined, Expr[]] => {
            const first = part(';');
            let test: Expr | undefined;
            if (peek().kind !== ';') test = expression(Infinity);
            semicolon();
            return [first, test, part(')')];
        });
        const body = block();
        return { kind: 'for', first, each, body, pos: head.pos, ...(test ? { test } : {}), ...(label ? { label } : {}) };
    };

    const statement = (): Stmt => {
        const head = peek();
        const name = head.kind === 'word' ? NAMES.get(head.text) : undefined;
        if (name?.kind === 'use') {
            next();
            const what = next();
            if (what.kind === 'version') {
                semicolon();
                return { kind: 'use', version: what.text, pos: head.pos };
            }
            if (what.kind !== 'word') return refuse(`after 'use', expected a version or a pragma, found ${show(what)}`, what.pos);
            // `use Name;` (step 18a, D344): one of the program's own files,
            // every part of its name capitalised, which no pragma's is.
            if (!PRAGMAS.has(what.text) && what.text.split('::').every(p => /^[A-Z]/.test(p))) {
                if (depth > 0) refuse(`use ${what.text} in a block: perl loads the module as it compiles the line, whether or not the block ever runs (T849); it stands at the top of the file (D344)`, head.pos);
                // (The module looked for before its list is read: one that
                // is not there is what is refused, whatever follows it.)
                locate?.(what.text, what.pos);
                const listed = peek().kind === ';' ? [] : importList(what.text);
                const after = next();
                for (const f of listed) {
                    const was = imports.get(f.name);
                    const whole_ = `${what.text}::${f.name}`;
                    if (was !== undefined && was.whole !== whole_) refuse(`${f.name} imported from ${what.text} and from ${was.whole.slice(0, was.whole.lastIndexOf('::'))}: perl takes the later one, silently (D350); a name is imported once`, f.pos);
                    imports.set(f.name, { whole: whole_, pos: f.pos });
                }
                return { kind: 'usemod', name: what.text, pos: head.pos, named: what.pos, semi: after.pos, imports: listed };
            }
            if (!PRAGMAS.has(what.text)) return refuse(`'use ${what.text}' is not in the language`, what.pos);
            const args = peek().kind === ';' ? [] : list();
            semicolon();
            return { kind: 'pragma', name: what.text, args, pos: head.pos };
        }
        // `no warnings 'recursion';` (D67): the pragma named `no warnings`.
        if (name?.kind === 'no') {
            next();
            const what = next();
            const pragma = `no ${what.text}`;
            if (what.kind !== 'word' || !PRAGMAS.has(pragma)) return refuse(`'${pragma}' is not in the language`, what.pos);
            const args = peek().kind === ';' ? [] : list();
            semicolon();
            return { kind: 'pragma', name: pragma, args, pos: head.pos };
        }
        // `sub NAME(PARAMETERS) { ... }` (D72). perl ties a named sub in a
        // loop or a sub to the first time round (T31).
        // (A sub with no name may begin one, as a value: step 14, T367's
        // `sub ($x) { sub ($y) { ... } }`, below.)
        if (name?.kind === 'sub' && tokens[i + 1]!.kind !== '{' && tokens[i + 1]!.kind !== '(') {
            next();
            if (depth > 0) refuse('a sub stands at the top level of the file: not in a block, a loop or another sub', head.pos);
            const named = next();
            if (named.kind !== 'word' && named.kind !== 'version') return refuse(`after 'sub' comes a name, found ${show(named)}`, named.pos);
            // perl ignores a sub named for one of its own words, or doesn't
            // compile the call (T28); it reads `v1_0` as a version string
            // where it hasn't seen the sub yet (T136); and it stops at a
            // name too long. Here, so that the definition is what is
            // refused, and not the first call of it.
            if (NAMES.has(named.text) || PERL_WORDS.has(named.text)) refuse(`a sub may not be called ${named.text}: perl has a meaning of its own for the word`, named.pos);
            if (named.kind === 'version' || isVersionString(named.text)) {
                refuse(`a sub may not be called ${named.text}: perl reads v and digits as a version, where it has not yet seen the sub`, named.pos);
            }
            if (named.text.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, named.pos);
            // (`sub A::f`: a sub of another package, which nothing here could call; T734.)
            if (named.text.includes('::')) refuse(`sub ${named.text}: a sub of another package is not in the language (D19): a sub has a plain name, and its package is the file's package line's or the package NAME { } block it stands in`, named.pos);
            // perl keeps `_` in main whatever package it is written in, as it
            // does a method of the name (T732): `Q::_(...)` dies, and a bare
            // `_(...)` anywhere is the one sub (T888).
            if (named.text === '_' && pkg !== 'main') refuse(`sub _ in package ${pkg}: perl keeps the name _ in main, whatever the package, so ${pkg}::_(...) dies and every package's _ is one sub (T888)`, named.pos);
            notImported('sub', named);
            // `sub NAME :export` (step 18d, D350): a sub of a module's own
            // package that a file using the module may import.
            let exported = false;
            if (peek().kind === ':') {
                const colon = next();
                const attr = next();
                if (attr.kind !== 'word' || !touching(i - 2)) return refuse(`an attribute is written hard against its colon, :export${attr.kind === 'word' ? `; perl takes ': ${attr.text}' too, and the language does not` : `, found ${show(attr)}`}`, attr.kind === 'word' ? colon.pos : attr.pos);
                if (attr.text !== 'export') refuse(`:${attr.text} is not an attribute the language has on a sub: :export (D350, D165)`, attr.pos);
                // (`:export($x)` is the attribute with an argument to perl,
                // `Invalid CODE attribute: export($x)`, and no signature.)
                if (peek().kind === '(' && touching(i - 1)) refuse(`:export hard against a bracket: perl reads the signature as the attribute's argument (T882); a blank stands between them, sub ${named.text} :export (...) { ... }`, peek().pos);
                if (module === undefined) refuse(`sub ${named.text} :export in the main file: a sub is exported by a module, a file that a use Name; loads (D350)`, attr.pos);
                if (pkg !== module || !filePkg) refuse(`sub ${named.text} :export in package ${pkg}: use ${module} qw(${named.text}); asks package ${module}, the file's own by its package line, and perl does not find it in another (D350, T883)`, attr.pos);
                if (peek().kind === ':') refuse(`a second attribute on sub ${named.text}: :export is the one a sub has (D350)`, peek().pos);
                exported = true;
            }
            const open = peek();
            if (open.kind !== '{' && open.kind !== '(' && !bareReturns()) return refuse(`after sub ${named.text} comes its signature, sub ${named.text}(...) { ... }, or its block, found ${show(open)}`, open.pos);
            const params = signature();
            const returns = returnsOf();
            if (returns !== undefined && peek().kind !== '{') unexpected(peek(), "'{' after returns and its type");
            const outer = inSub;
            inSub = true;
            const body = block();
            inSub = outer;
            return { kind: 'sub', name: whole(named.text), params, body, pos: head.pos, named: named.pos, end: tokens[i - 1]!.pos, ...(exported ? { exported: true as const } : {}), ...(returns ? { returns } : {}) };
        }
        // `package NAME;` and `package NAME { subs }` (step 18a, D19, D344).
        if (head.kind === 'word' && head.text === 'package') {
            next();
            if (depth > 0) refuse('package in a block: a package line stands at the top of the file, and a package NAME { ... } block at its top level', head.pos);
            const named = next();
            if (named.kind !== 'word') return refuse(`after package comes its name, found ${show(named)}`, named.pos);
            const parts = named.text.split('::');
            if (TYPE_NAMES.has(named.text)) refuse(`package ${named.text}: ${named.text} is a type's name (D366), and with such a package perl takes my ${named.text} $x; as it stands (T946); choose another name`, named.pos);
            if (named.text === 'main') refuse('package main: the subs of a file with no package line are main\'s already, and no file takes the name (D344, T873)', named.pos);
            if (parts.some(p => !/^[A-Z]/.test(p))) refuse(`package ${named.text}: every part of a package's name begins with a capital letter (D344, as a class's, D178): perl takes other names for its own words and pragmas`, named.pos);
            if (HELD_PACKAGES.has(parts[0]!)) refuse(`package ${named.text}: perl holds the package ${parts[0]} by the end of the preamble, and a sub put in it is put in perl's own (T873)`, named.pos);
            if (peek().kind === ';') {
                next();
                if (filePkg || pkg !== 'main') refuse(`a second package line: a file has one package, and a package NAME { ... } block says the rest (D344)`, head.pos);
                pkg = named.text;
                filePkg = true;
                return { kind: 'package', name: named.text, pos: head.pos, named: named.pos };
            }
            if (peek().kind !== '{') return refuse(`after package ${named.text} comes ';' or its block, found ${show(peek())}: a version is not in the language`, peek().pos);
            next();
            const outer = pkg;
            pkg = named.text;
            const subs: Sub[] = [];
            while (peek().kind !== '}') {
                const t = peek();
                if (t.kind === 'eof') unexpected(t, `'}' to end package ${named.text}`);
                if (!(t.kind === 'word' && t.text === 'sub' && tokens[i + 1]!.kind === 'word')) refuse(`${show(t)} in package ${named.text} { ... }: the block holds subs and nothing else (D344)`, t.pos);
                subs.push(statement() as Sub);
            }
            next();
            pkg = outer;
            return { kind: 'package', name: named.text, block: true, subs, pos: head.pos, named: named.pos };
        }
        // A block. An empty one is an anonymous hash to perl, `{}`, and a
        // statement that is only a value (T116).
        if (head.kind === '{') {
            // perl guesses that one which begins with a word, a string or a
            // number and a comma is a new hash (D113, T243).
            const [first, second] = [tokens[i + 1]!, tokens[i + 2]];
            if ((first.kind === 'str' || first.kind === 'int' || first.kind === 'num' || first.kind === 'word') && second?.kind === ',') {
                refuse(`a block that begins with ${show(first)} and a comma: perl guesses that it is a new hash; write +{ ... } for one, or put the list in brackets`, head.pos);
            }
            const body = block();
            if (body.length === 0) refuse("an empty block is an anonymous hash, to perl: put a statement in it, or take it out", head.pos);
            return { kind: 'block', body, pos: head.pos };
        }
        // A label, `NAME:`, and the loop it is on (D61).
        if (head.kind === 'word' && name === undefined && tokens[i + 1]?.kind === ':') {
            next();
            const colon = next();
            if (!isLabel(head.text)) refuse(`a label is written in capitals: ${head.text.toUpperCase()}:`, head.pos);
            if (colon.pos.line !== head.pos.line || colon.pos.col !== head.pos.col + head.text.length) {
                refuse(`a label is hard against its colon: ${head.text}:`, colon.pos);
            }
            const word = peek();
            const kind = word.kind === 'word' ? NAMES.get(word.text)?.kind : undefined;
            if (kind !== 'while' && kind !== 'for') {
                refuse(`a label is on a loop: after ${head.text}: comes while, until or for`, word.pos);
            }
            return loop({ name: head.text, pos: head.pos });
        }
        if (name?.kind === 'while' || name?.kind === 'for') return loop(undefined);
        if (name?.kind === 'class') return classStatement();
        // Step 17b: `role NAME`, a role (D333). `role` and a word are no
        // call, a call being bracketed (D21).
        if (name?.kind === 'role' && tokens[i + 1]?.kind === 'word') return classStatement();
        if (name?.kind === 'field' || name?.kind === 'method' || name?.kind === 'adjust') {
            return refuse(`${head.text} outside a class's block: it is a declaration of a class, class NAME { ${head.text} ... }`, head.pos);
        }
        // `do { ... } while TEST;` and `until` (step 16d, D253): the block
        // runs first. To perl it is no loop (T64): a `last` or `next` in
        // it leaves the loop round it, or dies, and a `my` in the block is
        // not seen by the test. `do { }` as a value is not in the language.
        if (head.kind === 'word' && head.text === 'do' && tokens[i + 1]!.kind === '{') {
            next();
            const open = peek();
            const body = block();
            const word = peek();
            const kind = word.kind === 'word' ? NAMES.get(word.text) : undefined;
            if (kind?.kind !== 'while') return refuse(`do { ... } is in the language followed by while or until, found ${show(word)}: do BLOCK as a value is not (D253)`, word.pos);
            next();
            // perl's `my` in the test is a variable of the statement's, seen
            // after it; and its line for a die there is its own (T316).
            for (let k = i, nested = 0; tokens[k]!.kind !== 'eof' && nested >= 0; k++) {
                const t = tokens[k]!;
                if (nested === 0 && (t.kind === ';' || t.kind === '}')) break;
                nested += t.kind === '(' || t.kind === '[' || t.kind === '{' ? 1 : t.kind === ')' || t.kind === ']' || t.kind === '}' ? -1 : 0;
                if (t.kind === 'word' && NAMES.get(t.text)?.kind === 'my') refuse(`my in the test of do { } ${word.text}: perl declares it for what follows the statement`, t.pos);
                // perl 5.42 runs `do { } while (die "x\n")` for ever (T663).
                if (t.kind === 'word' && t.text === 'die') refuse(`die in the test of do { } ${word.text}: perl 5.42 runs do { } while (die ...) for ever (T663); test in the block, or write the loop with while`, t.pos);
            }
            const test = unit(head.pos, () => expression(Infinity), true);
            if (isModifier(peek())) refuse(`a second modifier after do { } ${word.text}: perl does not compile it`, peek().pos);
            ending();
            const inner: Stmt = { kind: 'block', body, pos: open.pos };
            return { kind: 'while', test, body: [inner], post: true, pos: head.pos, ...(kind.until ? { negate: true as const } : {}) };
        }
        // `try { } catch ($e) { }` (step 15; D143). perl wants the catch
        // and its variable (T53), takes one catch, and warns of `finally`
        // (T313, D144).
        if (name?.kind === 'try') {
            next();
            if (peek().kind !== '{') unexpected(peek(), "'{' after try");
            const body = block();
            const word = peek();
            if (word.kind !== 'word' || NAMES.get(word.text)?.kind !== 'catch') return refuse('a try has a catch after its block: perl refuses it without one', word.pos);
            next();
            const open = next();
            if (open.kind !== '(') return refuse(`catch is followed by its variable in brackets, catch ($e): perl refuses it without (T53)`, open.pos);
            const v = next();
            if (v.kind !== 'var' || v.name === '') return refuse(`the variable of a catch is a scalar, catch ($e), found ${show(v)}`, v.pos);
            if (peek().kind === '[' || peek().kind === '{') unexpected(peek(), "')'");
            const shut = next();
            if (shut.kind !== ')') unexpected(shut, "')'");
            if (peek().kind !== '{') unexpected(peek(), "'{' after catch (...)");
            const handler = block();
            const more = peek();
            if (more.kind === 'word' && NAMES.get(more.text)?.kind === 'catch') refuse('a second catch: perl takes one', more.pos);
            if (more.kind === 'word' && more.text === 'finally') refuse('finally: perl 5.42 warns that it is experimental, and it is not in the language (D144)', more.pos);
            return { kind: 'try', body, var: { kind: 'my', name: own(v), pos: v.pos }, handler, pos: head.pos };
        }
        if (name?.kind === 'catch') return refuse('catch without a try before it', head.pos);
        // `...` (D145): a statement alone, and perl takes no modifier
        // after it (T315).
        if (head.kind === 'op' && NAMES.get(head.text)?.kind === 'yada') {
            next();
            const after = peek();
            if (!ends(after)) return refuse("'...' is a statement alone: perl does not compile anything after it but ';'", after.pos);
            ending();
            return { kind: 'do', expr: { kind: 'listop', op: 'die', args: [{ kind: 'str', text: '"Unimplemented"', value: 'Unimplemented', pos: head.pos }], pos: head.pos }, pos: head.pos };
        }
        if (name?.kind === 'if') {
            next();
            const arms = [arm(head, name.unless === true)];
            let otherwise: Stmt[] | undefined;
            for (;;) {
                const more = peek();
                const word = more.kind === 'word' ? NAMES.get(more.text) : undefined;
                if (word?.kind !== 'elsif' && word?.kind !== 'else') break;
                // `unless` with an `else` is an `if` written backwards (D54).
                if (name.unless) refuse(`${more.text} after unless: write it as an if`, more.pos);
                next();
                if (word.kind === 'elsif') {
                    arms.push(arm(more, false));
                } else {
                    otherwise = block();
                    break;
                }
            }
            return otherwise === undefined ? { kind: 'if', arms, pos: head.pos } : { kind: 'if', arms, otherwise, pos: head.pos };
        }
        return unit(head.pos, () => modified(head));
    };

    // An attribute, its colon next (step 17a): hard against its colon, its
    // argument in brackets hard against it, a word, and nothing else in the
    // brackets (T434). `wanted` says which may stand here.
    const attribute = (wanted: readonly string[]): { name: Attribute; arg?: Attribute } => {
        const colon = next();
        const word = next();
        if (word.kind !== 'word' || !touching(i - 2)) return refuse(`an attribute is written hard against its colon, :${wanted[0]}${word.kind === 'word' ? `; perl takes ': ${word.text}' too, and the language does not` : `, found ${show(word)}`}`, word.kind === 'word' ? colon.pos : word.pos);
        if (!wanted.includes(word.text)) return refuse(`:${word.text} is not an attribute the language has here: ${wanted.map(w => ':' + w).join(', ')}`, word.pos);
        const name = { name: word.text, pos: word.pos };
        if (peek().kind !== '(') return { name };
        if (!touching(i - 1)) refuse(`a blank between :${word.text} and its bracket: perl does not compile it (T434)`, peek().pos);
        const open = next();
        const arg = next();
        if (arg.kind === ')' && word.text === 'repr') return refuse(':repr() with nothing in its brackets: name the representation, :repr(ARRAY) (D339)', open.pos);
        if (arg.kind === ')') return refuse(`:${word.text}() with nothing in its brackets: write :${word.text} for the field's own name (T434)`, open.pos);
        if (arg.kind !== 'word' || !touching(i - 2)) return refuse(`:${word.text}(...) takes a name hard against its brackets, :${word.text}(name)${arg.kind === 'word' ? '; perl trims the blanks, and the language does not (T434)' : `, found ${show(arg)}`}`, arg.pos);
        const close = next();
        if (close.kind !== ')' || !touching(i - 2)) {
            if (close.kind === 'version' || close.kind === 'num' || close.kind === 'int') refuse(`a version in :${word.text}(...) is not in the language yet (D174)`, close.pos);
            return refuse(`:${word.text}(...) takes one name hard against its brackets, :${word.text}(name) (T434)`, close.pos);
        }
        return { name, arg: { name: arg.text, pos: arg.pos } };
    };

    // `:does(A, B)`, the colon next (step 17b): hard against its colon and
    // its bracket, each name a word, a comma hard after each but the last
    // and one blank before the next, nothing else (T434, T812: perl takes
    // blanks anywhere, and a blank alone is a version to it).
    const doesAttribute = (): Attribute[] => {
        next();
        const word = next();
        if (!touching(i - 2)) refuse("an attribute is written hard against its colon, :does; perl takes ': does' too, and the language does not", word.pos);
        if (peek().kind !== '(') refuse(':does takes its roles in brackets, :does(A, B)', peek().pos);
        if (!touching(i - 1)) refuse('a blank between :does and its bracket: perl does not compile it (T434)', peek().pos);
        const open = next();
        const roles: Attribute[] = [];
        for (;;) {
            const name = next();
            if (name.kind === ')' && roles.length === 0) return refuse(':does() with nothing in its brackets: name a role (T434)', open.pos);
            if (name.kind !== 'word' || !touching(i - 2) && roles.length === 0) return refuse(`:does(...) takes roles' names, the first hard against its bracket, :does(A, B)${name.kind === 'word' ? '; perl trims the blanks, and the language does not (T812)' : `, found ${show(name)}`}`, name.pos);
            if (roles.length > 0) {
                const comma = tokens[i - 2]!;
                if (!(name.pos.line === comma.pos.line && name.pos.col === comma.pos.col + 2)) refuse(`:does(...): one blank after each comma, :does(A, B) (T812)`, name.pos);
            }
            roles.push({ name: name.text, pos: name.pos });
            const after = next();
            if (!touching(i - 2)) refuse(`:does(...): a comma or the closing bracket hard after each name, :does(A, B) (T812)`, after.pos);
            if (after.kind === ')') return roles;
            if (after.kind !== ',') return refuse(`:does(...) takes roles' names with a comma between, :does(A, B), found ${show(after)}${after.kind === 'word' ? ': perl takes a version there (T812)' : ''}`, after.pos);
        }
    };

    // `class NAME { DECLARATIONS }` and `class NAME :isa(PARENT) { ... }`,
    // the word next (step 17a; D171, D174). Which names may stand is the
    // resolver's to say.
    // Step 17b: `role NAME { ... }` too, the same block less `sub` and
    // with `method NAME;` (D333), and `:does(A, B)` on either.
    const classStatement = (): Stmt => {
        const head = next();
        const word = head.text;
        const isRole = word === 'role';
        if (depth > 0) refuse(`a ${word} stands at the top level of the file: not in a block, a loop or a sub`, head.pos);
        const named = next();
        if (named.kind !== 'word') return refuse(`after ${word} comes its name, found ${show(named)}`, named.pos);
        const cls = named.text;
        if (TYPE_NAMES.has(cls)) refuse(`${word} ${cls}: ${cls} is a type's name (D366), and my ${cls} $x; would then be the ${word}'s to perl and the type's here (T946); choose another name`, named.pos);
        inClassNamed = cls;
        let isa: Attribute | undefined;
        let repr: Attribute | undefined;
        let does: Attribute[] | undefined;
        if (peek().kind === ';') refuse(`${word} ${cls}; with no block: a ${word} that runs to the end of the file is not in the language yet (D174${isRole ? ', D333' : ''}); ${word} ${cls} { ... }`, peek().pos);
        if (peek().kind === 'version' || peek().kind === 'num' || peek().kind === 'int') refuse(`${word} ${cls} and a version: not in the language yet (D174${isRole ? ', D333' : ''})`, peek().pos);
        while (peek().kind === ':') {
            if (tokens[i + 1]?.kind === 'word' && tokens[i + 1]!.text === 'does') {
                if (does !== undefined) refuse(':does twice: name every role in one, :does(A, B) (T434, T812)', tokens[i + 1]!.pos);
                does = doesAttribute();
                continue;
            }
            if (isRole && tokens[i + 1]?.kind === 'word' && tokens[i + 1]!.text === 'isa') refuse(`:isa on a role: a role has no parent, and the roles perl dies "Roles cannot use :isa" (D333)`, tokens[i + 1]!.pos);
            const { name, arg } = attribute(isRole ? ['does'] : ['isa', 'repr', 'does']);
            // Step 17c (D339): `:repr(SCALAR)`, `ARRAY`, `HASH` or `CODE`, once.
            if (name.name === 'repr') {
                if (repr !== undefined) refuse(':repr twice: a class has one representation (D339)', name.pos);
                if (arg === undefined) refuse(':repr takes its representation in brackets, :repr(ARRAY) (D339)', name.pos);
                if (!REPRESENTATIONS.has(arg!.name)) refuse(`:repr(${arg!.name}): the representations are SCALAR, ARRAY, HASH and CODE, named as reftype names them (D339)${['STR', 'INT', 'NUM'].includes(arg!.name) ? '; perl cannot tell a string\'s scalar from a number\'s, so SCALAR is all three' : ''}`, arg!.pos);
                repr = arg;
                continue;
            }
            if (isa !== undefined) refuse(':isa twice: a class has one parent', name.pos);
            if (arg === undefined) refuse(':isa takes its parent in brackets, :isa(PARENT)', name.pos);
            isa = arg;
        }
        if (peek().kind !== '{') unexpected(peek(), `'{' after ${word} ${cls}`);
        next();
        depth += 1;
        const body: (Field | Sub)[] = [];
        const defaults: Stmt[] = [];
        const method = (how: 'method' | 'lexical' | 'adjust' | 'classsub', at: Token, word: Token): Sub => {
            const outer = { inSub, blocks, inList };
            inSub = true;
            blocks = 0;
            inList = false;
            let params: Param[] = [];
            let bare = false;
            let returns: TypeAnn | undefined;
            if (how !== 'adjust') {
                notImported(how === 'classsub' ? 'sub' : 'method', word);
                const open = peek();
                bare = open.kind === '{' || bareReturns();
                const said = how === 'classsub' ? 'sub' : 'method';
                // A role's required method (step 17b): its name and
                // nothing else, perl's syntax error for a signature
                // (T809). And what it returns (step 25c, D388), `method
                // name returns Str;`, which erases to `method name ;`.
                if (how === 'method' && isRole && bareReturns()) {
                    const back = { i, erased: erased.length };
                    const required = returnsOf();
                    const end = peek();
                    if (end.kind === ';') {
                        next();
                        if (end.pos.line !== word.pos.line) refuse(`method ${word.text} returns ${required!.name} on one line and its ; on another: a requirement is written on one line (D388)`, end.pos);
                        return { kind: 'sub', name: word.text, params: [], body: [], pos: at.pos, named: word.pos, end: end.pos, method: { cls, how: 'required' }, returns: required! };
                    }
                    i = back.i;
                    erased.length = back.erased;
                }
                if (open.kind === ';' && how === 'method' && isRole) {
                    next();
                    return { kind: 'sub', name: word.text, params: [], body: [], pos: at.pos, named: word.pos, end: open.pos, method: { cls, how: 'required' } };
                }
                if (open.kind === ';') refuse(how === 'classsub' ? `sub ${word.text}; with no block: a declaration of a sub is not in the language` : `method ${word.text}; with no block: perl takes it, and dies when it is called (T419); a role's required method is written in a role (17b)`, open.pos);
                if (open.kind === ':' && tokens[i + 1]?.kind === 'word' && tokens[i + 1]!.text === 'export') refuse(`:export on a ${said} of a ${isRole ? 'role' : 'class'}: an export is a sub of a module's package, and in a class perl makes it a method as well (D350)`, open.pos);
                if (open.kind !== '{' && open.kind !== '(' && !bareReturns()) refuse(`after ${said} ${word.text} comes its signature or its block, found ${show(open)}: an attribute is not in the language`, open.pos);
                params = signature();
                returns = returnsOf();
            }
            if (peek().kind !== '{') unexpected(peek(), how === 'adjust' ? "'{' after ADJUST" : "'{' after the signature");
            const block_ = block();
            ({ inSub, blocks, inList } = outer);
            return { kind: 'sub', name: how === 'adjust' ? 'ADJUST' : word.text, params, body: block_, pos: at.pos, named: word.pos, end: tokens[i - 1]!.pos, method: bare && how !== 'classsub' ? { cls, how, bare } : { cls, how }, ...(returns ? { returns } : {}) };
        };
        while (peek().kind !== '}' && peek().kind !== 'eof') {
            const t = peek();
            const kind = t.kind === 'word' ? NAMES.get(t.text)?.kind : undefined;
            if (kind === 'field') {
                const field = unit(t.pos, () => fieldDeclaration(cls));
                body.push(field);
                if (field.default !== undefined) defaults.push({ kind: 'do', expr: field.default, pos: field.pos });
                const v = field.var;
                const value: Expr = v.kind === 'my' ? { kind: 'var', name: v.name, pos: v.pos } : { kind: 'array', name: v.name, pos: v.pos, ...(v.hash ? { hash: true as const } : {}) };
                if (field.reader !== undefined) {
                    const r = field.reader;
                    body.push({ kind: 'sub', name: r.name, params: [], body: [{ kind: 'do', expr: value, pos: r.pos }], pos: r.pos, named: r.pos, end: r.pos, method: { cls, how: 'reader', field } });
                }
                if (field.writer !== undefined) {
                    const w = field.writer;
                    const given: Expr = { kind: 'var', name: ' value', pos: w.pos };
                    const store: Stmt = { kind: 'do', expr: { kind: 'assign', op: '=', target: { kind: 'var', name: v.name, pos: w.pos }, value: given, pos: w.pos }, pos: w.pos };
                    body.push({ kind: 'sub', name: w.name, params: [{ my: { kind: 'my', name: ' value', pos: w.pos }, pos: w.pos }], body: [store, { kind: 'do', expr: { kind: 'var', name: 'self', pos: w.pos }, pos: w.pos }], pos: w.pos, named: w.pos, end: w.pos, method: { cls, how: 'writer', field } });
                }
            } else if (kind === 'method') {
                next();
                const word = next();
                if (word.kind !== 'word') refuse(`after method comes its name, found ${show(word)}`, word.pos);
                body.push(method('method', t, word));
            } else if (kind === 'my' && tokens[i + 1]!.kind === 'word' && tokens[i + 1]!.text === 'method') {
                next();
                next();
                const word = next();
                if (word.kind !== 'word') refuse(`after my method comes its name, found ${show(word)}`, word.pos);
                body.push(method('lexical', t, word));
            } else if (kind === 'adjust') {
                next();
                if (peek().kind !== '{') refuse('ADJUST takes a block and nothing else: ADJUST { ... }', peek().pos);
                body.push(method('adjust', t, t));
            } else if (kind === 'sub' && isRole) {
                refuse(`sub in a role: the roles perl does not compose it into the classes that do the role, so a call of it there dies (T421, D333); a method says it`, t.pos);
            } else if (kind === 'sub') {
                // A class method (D323), called on a class's name.
                next();
                const word = next();
                if (word.kind !== 'word') refuse(`after sub comes its name, found ${show(word)}: a sub with no name is a value, and a class's block holds declarations (D171)`, word.pos);
                body.push(method('classsub', t, word));
            } else {
                const what = kind === 'my' ? 'a my in a class\'s block, which perl runs where the block stands, so that it is undef until then (D171, T408); a field says it'
                    : kind === 'use' || kind === 'no' ? 'a pragma in a class\'s block (D171): the pragmas go at the top of the file'
                    : kind === 'class' || kind === 'role' ? `a ${t.text} in a ${word} (D171)`
                    : `${show(t)} in a ${word}'s block: it holds field, method, my method and ADJUST, and perl runs anything else where the block stands (D171, T408)`;
                refuse(what, t.pos);
            }
        }
        depth -= 1;
        inClassNamed = undefined;
        const close = next();
        if (close.kind !== '}') unexpected(close, "'}'");
        if (isRole) {
            const role: Role = { kind: 'role', name: cls, body, pos: head.pos, named: named.pos, ...(does ? { does } : {}) };
            return role;
        }
        const init: Sub = { kind: 'sub', name: ' init', params: [], body: defaults, pos: head.pos, named: named.pos, end: close.pos, method: { cls, how: 'init' } };
        const made: Class = { kind: 'class', name: cls, ...(isa ? { isa } : {}), ...(repr ? { repr } : {}), ...(does ? { does } : {}), body, init, pos: head.pos, named: named.pos };
        return made;
    };

    // `field VARIABLE ATTRIBUTES = DEFAULT;`, the word next (step 17a).
    const fieldDeclaration = (cls: string): Field => {
        const head = next();
        const type = typeBefore('field');
        const v = next();
        if (v.kind !== 'var' && v.kind !== 'array' && v.kind !== 'hash') return refuse(`after field comes a variable, $x, @a or %h, found ${show(v)}`, v.pos);
        if (v.name === '' ) return refuse('a field has a name', v.pos);
        if (v.kind === 'var') own(v);
        if (v.name === 'self') refuse(`field ${v.text}: perl hides the object behind it, in silence (D178, T430); choose another name`, v.pos);
        const variable = v.kind === 'var' ? { kind: 'my' as const, name: v.name, pos: v.pos, ...(type ? { type } : {}) } : v.kind === 'hash' ? { kind: 'myarray' as const, name: v.name, hash: true as const, pos: v.pos, ...(type ? { type } : {}) } : { kind: 'myarray' as const, name: v.name, pos: v.pos, ...(type ? { type } : {}) };
        let param: Attribute | undefined;
        let reader: Attribute | undefined;
        let writer: Attribute | undefined;
        const bare = v.text.replace(/^[$@%]/, '');
        while (peek().kind === ':') {
            const { name, arg } = attribute(['param', 'reader', 'writer']);
            const as = { name: arg?.name ?? (name.name === 'writer' ? `set_${bare}` : bare), pos: arg?.pos ?? name.pos };
            if (name.name === 'param') {
                if (param !== undefined) refuse(':param twice on one field (T434)', name.pos);
                if (v.kind !== 'var') refuse(`:param on ${v.text}: perl takes it on a scalar field alone`, name.pos);
                param = as;
            } else if (name.name === 'reader') {
                if (reader !== undefined) refuse(':reader twice on one field: perl makes two readers (T434)', name.pos);
                reader = as;
            } else {
                if (writer !== undefined) refuse(':writer twice on one field (T434)', name.pos);
                if (v.kind !== 'var') refuse(`:writer on ${v.text}: perl takes it on a scalar field alone`, name.pos);
                writer = as;
            }
        }
        const assign = peek();
        let op: string | undefined;
        let given: Expr | undefined;
        if (assign.kind === 'op' && (assign.text === '=' || assign.text === '//=' || assign.text === '||=')) {
            next();
            op = assign.text;
            if (op !== '=' && param === undefined) refuse(`'${op}' on a field with no :param: a default with ${op} is for a parameter that may be given undef or false`, assign.pos);
            const outer = inList;
            inList = false;
            given = expression(infixOp('=')!.row + 1);
            inList = outer;
        } else if (assign.kind === 'op') {
            refuse(`'${assign.text}' after a field: its default is given with =, //= or ||=`, assign.pos);
        }
        const after = peek();
        if (after.kind === ',') refuse("a comma after a field's default: perl takes the field and its default for the first item of a list; put the list in brackets", after.pos);
        if (after.kind === 'op' && infixOp(after.text)) refuse(`'${after.text}' after a field's default joins it to what follows, to perl: bracket the default`, after.pos);
        if (after.kind === 'word' && isModifier(after)) refuse(`${after.text} after a field: a field is declared whatever happens; a modifier is not in the language there`, after.pos);
        ending();
        void cls;
        const field: Field = { kind: 'field', var: variable, pos: head.pos, ...(param ? { param } : {}), ...(reader ? { reader } : {}), ...(writer ? { writer } : {}), ...(op ? { op } : {}), ...(given ? { default: given } : {}) };
        return field;
    };

    // A statement that is not a block, a loop, an `if` or a `try`, and
    // the modifier after it if it has one.
    const modified = (head: Token): Stmt => {
        const inner = simple();
        // `STATEMENT if TEST;`, `unless`, `while`, `until`
        const word = peek();
        const modifier = word.kind === 'word' ? NAMES.get(word.text) : undefined;
        if (modifier?.kind !== 'if' && modifier?.kind !== 'while' && modifier?.kind !== 'for') {
            ending();
            return inner;
        }
        next();
        if (modifier.kind === 'for') {
            // `STATEMENT for LIST;` (step 10b). perl's `last for 1, 2;`
            // leaves the modifier's own loop (T191).
            if (inner.kind === 'return' || inner.kind === 'jump') refuse(`${inner.kind === 'return' ? 'return' : inner.name} ${word.text}: under a ${word.text} it would leave the ${word.text}'s own loop, to perl; write the loop with a block`, word.pos);
            const items = list();
            if (isModifier(peek())) refuse(`a second modifier after ${word.text}'s list: perl does not compile it`, peek().pos);
            ending();
            return { kind: 'foreach', var: { kind: 'my', name: '_', pos: word.pos }, items, body: [inner], modifier: true, pos: inner.pos };
        }
        if (inner.kind === 'return' && modifier.kind === 'while') {
            refuse(`return ${word.text}: a return takes an if or an unless`, word.pos);
        }
        const test = expression(Infinity);
        ending();
        if (modifier.kind === 'while') {
            return modifier.until ? { kind: 'while', test, negate: true, body: [inner], modifier: true, pos: inner.pos }
                : { kind: 'while', test, body: [inner], modifier: true, pos: inner.pos };
        }
        const one: Arm = modifier.unless ? { test, negate: true, body: [inner], pos: word.pos } : { test, body: [inner], pos: word.pos };
        return { kind: 'if', arms: [one], modifier: true, pos: inner.pos };
    };

    const body: Stmt[] = [];
    while (peek().kind !== 'eof') {
        // A module's last `1;` (step 18a, T871): what a file had to end
        // with before `use v5.42`, and perl warns of no such statement
        // there. It does nothing.
        const [t, semi, end] = [peek(), tokens[i + 1], tokens[i + 2]];
        if (module !== undefined && t.kind === 'int' && t.text === '1' && semi?.kind === ';' && end?.kind === 'eof') { i += 2; break; }
        const s = statement();
        body.push(s);
        // A package's block is its mark, and then its subs.
        if (s.kind === 'package' && s.subs) body.push(...s.subs);
    }
    return { kind: 'program', body, end: peek().pos, ...(erased.length ? { erased } : {}) };
};
