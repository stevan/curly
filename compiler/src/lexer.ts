// Text to tokens: the whole file at once, a line and column on each (D29).
// White space and comments are dropped. Character tests, not regexes.
//
// The lexer knows whether a value or an operator may come next, by the
// token before: after a value a dot joins and `x` repeats, and before one
// a dot begins `.5` and `x` is a word (T90). D29 has the parser tell it;
// the last token says as much, and will until `/` can begin a pattern.
import { refuse } from './errors.ts';
import { NAMES, NAME_MAX_LENGTH, OPERATORS, STRINGWISE, infixOp, isScalarValue, prefixOp, stepOp, isFileTest } from './names.ts';
import type { Pos } from './ast.ts';

export type Token =
    // `asFunction`: the word is `say` or `print`, one blank and a bracket
    // follow it, and perl's look along the line for the end of the call
    // fails, so that it warns `say (...) interpreted as function` (T76).
    | { kind: 'word'; text: string; pos: Pos; asFunction?: true }
    | { kind: 'int' | 'num'; text: string; pos: Pos }
    // `text` is the literal as written, quotes and all; `value` is the
    // string it stands for. `pieces`: it has a variable in it (step 11a),
    // and is these from left to right; `value` is then nothing.
    // `bare`: a word that perl makes a string of, alone in a hash's
    // braces or before `=>` (step 12; T214, T215).
    | { kind: 'str'; text: string; value: string; pos: Pos; pieces?: readonly Piece[]; bare?: true }
    | { kind: 'version'; text: string; pos: Pos }
    // `qw(...)`, its words (step 16a, D122): a bracketed list of strings.
    | { kind: 'qw'; text: string; words: readonly string[]; pos: Pos }
    // A variable: `text` is `$name`.
    // (`handle`: it stands first after `say`, `print` or `printf`, a blank
    // and what begins a value after it: the file handle written to, step
    // 21b, D278.)
    | { kind: 'var'; text: string; name: string; pos: Pos; handle?: true }
    // An array, `@name`, and its last index, `$#name`.
    | { kind: 'array' | 'lastindex'; text: string; name: string; pos: Pos }
    // A hash, `%name` (step 12).
    | { kind: 'hash'; text: string; name: string; pos: Pos }
    // `subscript`: the brace opens or closes the key of a hash's element,
    // `$h{...}`, or of one through a reference, `->{...}` and `$h{a}{...}`.
    // `anon`: it opens or closes a new hash, `{ LIST }`, where a value may
    // begin (step 13a; D113). A `,` whose text is `=>` is the fat comma.
    // `deref`: the brace opens or closes what the whole container through
    // a reference is worked out from, `@{ EXPR }` (step 13b).
    // `sub`: the brace opens or closes the block of a sub with no name,
    // whose end ends a value (step 14).
    | { kind: ';' | '(' | ')' | ',' | '?' | ':' | '{' | '}' | '[' | ']'; text: string; pos: Pos; subscript?: true; anon?: true; deref?: true; sub?: true; inline?: true; handle?: true }
    // The sigil of a whole container through a reference, `@`, `%` or
    // `$#`, its brace next (step 13b; D108); and `$`, the scalar through
    // one, `${ EXPR }` (step 13c).
    | { kind: 'cast'; text: '@' | '%' | '$#' | '$'; pos: Pos }
    | { kind: 'op'; text: string; pos: Pos }
    // `<STDIN>`, the one readline of step 21a (D211); and `<$name>`, of a
    // file handle in a scalar variable, `name` (step 21b, D281).
    | { kind: 'readline'; text: string; pos: Pos; name?: string }
    // A pattern (step 19): `/.../FLAGS`, or `m` and a bracket. `body` is
    // what stands between its delimiters as written, `bodyPos` where it
    // begins; compiler/src/regex.ts reads it.
    | { kind: 'match'; text: string; body: string; bodyPos: Pos; flags: string; flagsPos: Pos; pos: Pos }
    // `tr/SEARCH/REPLACEMENT/FLAGS` and `y` (step 20a): the two lists as
    // written, for trans.ts to read.
    | { kind: 'trans'; text: string; word: string; search: string; searchPos: Pos; replacement: string; replacementPos: Pos; flags: string; flagsPos: Pos; pos: Pos }
    // `s/PATTERN/REPLACEMENT/FLAGS` (step 20c): the pattern as written, for
    // regex.ts, and the replacement a string's text and pieces; under /e
    // (`code`) the replacement is the tokens that follow, to a `substEnd`.
    | { kind: 'subst'; text: string; body: string; bodyPos: Pos; flags: string; flagsPos: Pos; pos: Pos; code: boolean; replacement: { value: string; pieces?: Piece[] }; replacementPos: Pos }
    | { kind: 'substEnd'; text: string; pos: Pos }
    // `$1` to `$9`, `${1}` to `${9}`, and `$&` (`n` 0), in an /e
    // replacement's code (D352).
    | { kind: 'group'; text: string; n: number; pos: Pos }
    | { kind: 'eof'; text: string; pos: Pos };

// An index in a string (D91): a whole number, with a minus or without, or
// a scalar variable; and in a slice a range between two of them.
export type Index =
    | { kind: 'int'; text: string; negative: boolean; pos: Pos }
    | { kind: 'var'; name: string; pos: Pos }
    // In a replacement, `$1` to `$9` and `$&` (step 20c, D364).
    | { kind: 'group'; n: number; pos: Pos }
    | { kind: 'range'; from: Index; to: Index; pos: Pos };

// A piece of a string that has a variable in it (D92): text, or one of
// the shapes that interpolate. `pos` is the `$`'s or the `@`'s.
// The words after `print $x ` that are operators, or begin no value: with
// one of them `$x` is no file handle to perl, but what is printed (T684;
// toke.c's list, and the modifiers, which begin no list).
const HANDLE_NOT = new Set(['x', 'eq', 'ne', 'lt', 'gt', 'le', 'ge', 'cmp', 'and', 'or', 'xor', 'if', 'unless', 'while', 'until', 'for', 'foreach', 'isa', 'does']);

export type Piece =
    | { kind: 'text'; value: string }
    | { kind: 'var' | 'array' | 'lastindex'; name: string; pos: Pos }
    | { kind: 'elem'; name: string; index: Index; pos: Pos }
    // `$name{key}` (step 12b; D99): the key a word or a scalar variable.
    | { kind: 'helem'; name: string; key: Key; pos: Pos }
    | { kind: 'slice'; name: string; indexes: readonly Index[]; pos: Pos }
    // Step 13d (D111): an element through a reference, `$r->[0]`,
    // `$r->{k}`, `$a[0][1]`, `$h{a}{b}`, its head a scalar variable or an
    // element; the whole array through one, `$r->@*` and `@{ $r }`, and with
    // `last` its last index, `$r->$#*` and `$#{ $r }`; the scalar through
    // one, `$r->$*` and `${ $r }`; and a slice through one, `$r->@[...]`.
    | { kind: 'chain'; head: Piece; index?: Index; key?: Key; pos: Pos }
    | { kind: 'deref'; head: Piece; last?: true; pos: Pos }
    | { kind: 'sderef'; head: Piece; pos: Pos }
    | { kind: 'dslice'; head: Piece; indexes: readonly Index[]; pos: Pos }
    // Step 16d (D256): what a case escape covers, `\U...\E`, `\L...\E`,
    // `\Q...\E`, and `\u` or `\l`, which covers the rest of the string;
    // `op` the builtin it is.
    | { kind: 'case'; op: 'uc' | 'lc' | 'ucfirst' | 'lcfirst' | 'quotemeta'; pieces: readonly Piece[]; pos: Pos }
    // `$!` (step 21b; D273).
    | { kind: 'errno'; pos: Pos }
    // In a replacement (step 20c, D352): `$1` to `$9` and `${1}` to
    // `${9}`, what that group of the match being replaced captured, and
    // `$&` (`n` 0), the whole of it.
    | { kind: 'group'; n: number; pos: Pos };

// A key in a string (D99): a word, or a scalar variable.
export type Key = { kind: 'word'; text: string } | { kind: 'var'; name: string; pos: Pos } | { kind: 'group'; n: number; pos: Pos };

const INDEX = 'in a string an index is a whole number or a scalar variable (D91): take the index into a my first';
const INDEX_MAX = 9223372036854775807n;
const KEY = 'in a string a key is a word or a scalar variable, hard against its braces (D99): take the key into a my first';

const isDigit = (c: string) => c >= '0' && c <= '9';
const isOctalDigit = (c: string) => c >= '0' && c <= '7';
const isHexDigit = (c: string) => isDigit(c) || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F');
const isWordStart = (c: string) => (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c === '_';
const isWord = (c: string) => isWordStart(c) || isDigit(c);
const isBlank = (c: string) => c === ' ' || c === '\t' || c === '\n';

// The postfix forms of the whole container through a reference (step 13b),
// and of the scalar through one (step 13c).
const WHOLE = new Set(['->@*', '->%*', '->$#*', '->$*']);

const codePoint = (c: number) => 'U+' + c.toString(16).toUpperCase().padStart(4, '0');

// The escapes of a double-quoted string that are one letter (D43).
const ESCAPES: Readonly<Record<string, string>> = {
    n: '\n', t: '\t', r: '\r', f: '\f', b: '\b', a: '\x07', e: '\x1b',
};

// `file` (step 18a): the number of a module's file, which every position
// of it carries; the main file has none.
export const lex = (src: string, file?: number): Token[] => {
    const tokens: Token[] = [];
    // `i` counts UTF-16 units and `col` code points: a character past
    // U+FFFF is two of the first and one of the second.
    // A byte-order mark at offset 0 is skipped, as perl does; anywhere
    // else U+FEFF stays a character past ASCII (D322).
    let i = src.charCodeAt(0) === 0xfeff ? 1 : 0;
    let line = 1;
    let col = 1;
    // The first line on which a character past ASCII may stand: the one
    // after `use utf8;` (T73).
    let utf8From = Infinity;
    // The line the last token ended on (a string may end lines after it
    // began), and where in the source it ended.
    let lastLine = 0;
    let lastEnd = 0;
    // Step 20c (D352): in a replacement's text (`replacing`), and in an /e
    // replacement's code, `$1` to `$9` and `$&` are the match's (`groups`).
    // `region`: the code of an /e replacement being read, where it ends
    // (its closing delimiter), and where the lexer goes on from after it.
    let groups = false;
    let replacing = false;
    let region: { end: number; resume: [number, number, number]; at: Pos } | undefined;
    // How many brackets of a sub's signature are open: there, and nowhere
    // else, a `$` may stand alone, a parameter with no name (D72).
    let signature = 0;
    // For each brace that is open, what it opened: a hash's key, a new
    // hash, or a block (step 13a).
    // (`sderef`: the braces of `${ EXPR }`, step 13c.)
    const braces: ('subscript' | 'anon' | 'block' | 'deref' | 'sderef' | 'sub' | 'handle')[] = [];
    // For each block that is open, whether it stands in an expression: the
    // block of a `do`, a `map`, a `grep` or a `sort`, after whose closing
    // brace perl looks for an operator or a list and never for a statement
    // (T674).
    const inline: boolean[] = [];
    // Whether the signature that is open is a sub's with no name, and the
    // index of the `)` that closed the last such one: the block after it is
    // that sub's (step 14).
    let anonSignature = false;
    let anonClosed = -1;
    const at = (): string => src[i] ?? '';
    const pos = (): Pos => (file === undefined ? { line, col } : { line, col, file });
    const push = (t: Token): void => {
        tokens.push(t);
        lastLine = line;
        lastEnd = i;
    };

    // Every character of the file passes through here, a comment's too,
    // so this is the one place that says which characters a program may
    // hold: tab, newline and printable ASCII (D16); and, in a string or a
    // comment (`inText`) on a line after `use utf8;`, any other character
    // but a control. perl 5.42 refuses a byte past ASCII without `use
    // utf8` even in a comment, and on the line that says `use utf8;`
    // itself (T73); it ends the program at a ^D or ^Z outside a string,
    // and takes a lone carriage return for white space that doesn't end a
    // line. None is worth having.
    const take = (inText = false): string => {
        const n = src.codePointAt(i)!;
        const c = String.fromCodePoint(n);
        if (n > 0x7f) {
            if (line < utf8From) refuse(`a character past ASCII (${codePoint(n)}) needs 'use utf8;' on a line before it`, pos());
            if (!inText) refuse(`a character past ASCII (${codePoint(n)}) outside a string or a comment is not in the language`, pos());
            // Half of a pair: the driver refuses a file that isn't UTF-8,
            // and this is for a caller that isn't the driver.
            if (!isScalarValue(n)) refuse(`${codePoint(n)} is not a character`, pos());
        }
        if ((n < 0x20 && c !== '\t' && c !== '\n') || n === 0x7f) refuse(`a control character (${codePoint(n)}) is not in the language`, pos());
        i += c.length;
        if (c === '\n') { line += 1; col = 1; } else col += 1;
        return c;
    };
    const run = (more: (c: string) => boolean, inText = false): string => {
        let text = '';
        while (i < src.length && more(at())) text += take(inText);
        return text;
    };

    // A numeric literal (D38). The token is the literal as written; what
    // it is worth, and whether it is too large, are the parser's and the
    // checker's. What is refused here is a shape perl warns about or reads
    // as something else: an underscore that isn't between two digits
    // (T82); a point with no digit after it; and a number that runs into
    // a letter, a digit or a dot, which to perl is a hex float, a version
    // string, or a number joined to the next as a string (T62, T78).
    const number = (start: Pos): Token => {
        const from = i;
        const digitsOf = (ok: (c: string) => boolean): string => run(ch => ok(ch) || ch === '_');
        let kind: 'int' | 'num' = 'int';
        const parts: string[] = [];
        const based = at() === '0' && 'xXbBoO'.includes(src[i + 1] ?? ' ');
        if (based) {
            const letter = src[i + 1]!.toLowerCase();
            take(); take();
            parts.push(digitsOf(letter === 'x' ? isHexDigit : letter === 'b' ? ch => ch === '0' || ch === '1' : isOctalDigit));
        } else {
            if (isDigit(at())) parts.push(digitsOf(isDigit));
            if (at() === '.' && src[i + 1] !== '.') {
                if (!isDigit(src[i + 1] ?? '') && !isWord(src[i + 1] ?? '')) {
                    refuse(`${src.slice(from, i)}. ends with a point: write ${src.slice(from, i)}.0`, start);
                }
                if (isDigit(src[i + 1] ?? '')) {
                    take();
                    kind = 'num';
                    parts.push(digitsOf(isDigit));
                }
            }
            const sign = src[i + 1] === '+' || src[i + 1] === '-' ? 1 : 0;
            if ((at() === 'e' || at() === 'E') && isDigit(src[i + 1 + sign] ?? '')) {
                take();
                if (sign) take();
                kind = 'num';
                parts.push(digitsOf(isDigit));
            }
        }
        // (`1..3` is a range: two dots are an operator, and no part of
        // either number.)
        if (isWord(at()) || (at() === '.' && src[i + 1] !== '.')) {
            refuse(`${src.slice(from, i) + run(ch => isWord(ch) || ch === '.')} is not a number in the language`, start);
        }
        const text = src.slice(from, i);
        // Each run of digits: digits, and single underscores between them.
        const wellFormed = (part: string) => part !== '' && part.split('_').every(group => group !== '');
        if (!parts.every(wellFormed)) {
            refuse(text.includes('_') ? `${text}: an underscore goes between two digits` : `${text} is not a number in the language`, start);
        }
        return { kind, text, pos: start };
    };

    // `\x{...}`, `\o{...}` and `\N{U+...}`: digits of one base between
    // braces, and nothing else, which is less than perl takes (it allows
    // blanks and underscores in some) and none of what it warns about.
    // The opening brace is next.
    const braced = (where: Pos, shown: string, ok: (c: string) => boolean, base: number): string => {
        take();
        const digits = run(ok);
        if (digits === '' || at() !== '}') {
            refuse(`${shown}...}: ${base === 16 ? 'hex' : 'octal'} digits between the braces, and nothing else`, where);
        }
        take();
        const n = parseInt(digits, base);
        if (!isScalarValue(n)) refuse(`${shown}${digits}} is not a character: a surrogate, or past U+10FFFF`, where);
        return String.fromCodePoint(n);
    };

    // What a backslash and the characters after it stand for in a
    // double-quoted string (D43); the backslash, at `where`, is taken.
    // Refused: what perl warns about (a letter or a digit that is no
    // escape; one hex digit, or an octal escape, that a character which
    // isn't a digit of its base cuts short), what it reads in silence as
    // a NUL (`\x` alone, T86), and what belongs to interpolation or needs
    // every character's name (`\U`, `\Q`, `\N{NAME}`, `\c`).
    const escape = (where: Pos): string => {
        if (i >= src.length) return '';     // the caller says the string never ends
        const c = take(true);
        if (ESCAPES[c] !== undefined) return ESCAPES[c];
        if (isOctalDigit(c)) {
            let digits = c;
            while (digits.length < 3 && isOctalDigit(at())) digits += take();
            if (digits.length < 3 && isDigit(at())) {
                refuse(`\\${digits}${at()}: an octal escape that ${at()} cuts short, and perl warns: write \\${digits.padStart(3, '0')}`, where);
            }
            return String.fromCodePoint(parseInt(digits, 8));
        }
        if (c === 'x' && at() === '{') return braced(where, '\\x{', isHexDigit, 16);
        if (c === 'x') {
            const digits = (isHexDigit(at()) ? take() : '') + (isHexDigit(at()) ? take() : '');
            if (digits.length !== 2) refuse(`\\x${digits}: \\x takes two hex digits, or any number in braces: \\x0A, \\x{263A}`, where);
            return String.fromCodePoint(parseInt(digits, 16));
        }
        if (c === 'o' && at() === '{') return braced(where, '\\o{', isOctalDigit, 8);
        if (c === 'N' && src.startsWith('{U+', i)) {
            take(); take();
            // `braced` takes the third character, as it does a brace.
            return braced(where, '\\N{U+', isHexDigit, 16);
        }
        if (isWord(c) && c !== '_') {
            refuse(`\\${c}${c === 'N' ? '{...}' : ''} is not an escape in the language`, where);
        }
        if (c >= ' ' && c <= '~') return c;
        return refuse(`a backslash before ${c === '\n' ? 'the end of a line' : c === '\t' ? 'a tab' : codePoint(c.codePointAt(0)!)} is not in the language`, where);
    };

    // One index in a string, the next character its first (D91). A number
    // is the language's own whole-number literal: with a leading zero it
    // is octal to perl, in silence, and from 2^63 perl wraps it round to
    // the other end of the array (T211). `open` is the bracket's place,
    // for an index that the end of the string cuts short.
    const index = (open: Pos): Index => {
        const where = pos();
        const cut = (): never => (i >= src.length || at() === '"'
            ? refuse('an index in a string that does not close: write \\[ for the character', open)
            : refuse(INDEX, pos()));
        if (at() === '$') {
            take();
            // In a replacement a group is a scalar as a variable is
            // (step 20c, D364): `$a[$1]`.
            if (groups && (isDigit(at()) || at() === '&')) return { kind: 'group', n: group(where)!, pos: where };
            if (!isWordStart(at())) refuse(INDEX, where);
            const name = run(isWord);
            if (name.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, where);
            return { kind: 'var', name, pos: where };
        }
        const negative = at() === '-';
        if (negative) {
            if (!isDigit(src[i + 1] ?? '')) refuse(INDEX, where);
            take();
        }
        if (!isDigit(at())) cut();
        const digitsAt = pos();
        const digits = run(isDigit);
        if (digits.length > 1 && digits[0] === '0') refuse(`${digits} in an index in a string: a leading zero makes it octal, to perl; write the number without it`, digitsAt);
        if (BigInt(digits) > INDEX_MAX) refuse(`an index of ${INDEX_MAX + 1n} or more in a string: perl wraps it round to the other end of the array`, digitsAt);
        return { kind: 'int', text: digits, negative, pos: where };
    };

    // The indexes between square brackets in a string, the bracket next:
    // one for an element; for a slice, any number with commas between,
    // each an index or a range between two, and a comma after the last
    // if wanted. Blanks where perl takes them, and all of it on one line:
    // to perl this is code, with comments, quotes and calls (T202).
    const indexes = (slice: boolean): Index[] => {
        const open = pos();
        take();
        const blanks = (): void => { while (at() === ' ') take(); };
        const cut = (): never => (i >= src.length || at() === '"'
            ? refuse('an index in a string that does not close: write \\[ for the character', open)
            : refuse(INDEX, pos()));
        const found: Index[] = [];
        for (;;) {
            blanks();
            let one = index(open);
            blanks();
            if (slice && src.startsWith('..', i)) {
                const dots = pos();
                take(); take();
                blanks();
                const to = index(open);
                blanks();
                one = { kind: 'range', from: one, to, pos: dots };
            }
            found.push(one);
            if (slice && at() === ',') {
                take();
                blanks();
                if (at() === ']') break;
                continue;
            }
            if (at() === ']') break;
            cut();
        }
        take();
        return found;
    };

    // In a replacement (step 20c, D352), what stands after a `$` just taken
    // at `where`, if it is one of a match's: `$1` to `$9`, `${1}` to `${9}`
    // and `$&`, the group's number (0 for `$&`); undefined for anything
    // else. perl reads `$0` as the program's name (T932), `$10` and up as
    // groups past the ninth, and a subscript after `$1` or `$&` as an
    // element of its own `@1`, `%1`, `@&` or `%&` (T931, as T689 for `$!`);
    // after `${1}` it is text. Of the rest a match sets, none is in.
    const group = (where: Pos): number | undefined => {
        const c = at();
        if (c === '`' || c === "'" || c === '+') {
            refuse(`$${c} in a replacement: of what a match sets, $1 to $9 and $& are in a replacement, and nothing else (D352, D228)`, where);
        }
        const braced = c === '{' && isDigit(src[i + 1] ?? '');
        if (!braced && !isDigit(c) && c !== '&') return undefined;
        if (braced) take();
        const shown = (n: string): string => (braced ? `\${${n}}` : `$${n}`);
        let n = 0;
        if (c === '&') take();
        else {
            const digits = run(isDigit);
            if (digits[0] === '0') refuse(`${shown(digits)} in a replacement: perl reads ${digits === '0' ? 'the program\'s name there, not the match (T932); $& is the whole match' : 'no such variable, and does not compile it'}`, where);
            if (digits.length > 1) refuse(`${shown(digits)} in a replacement: of the groups, $1 to $9 are in the language (D352)`, where);
            n = Number(digits);
        }
        if (braced) {
            if (at() !== '}') refuse('in a replacement a group in braces is a digit hard against both of them: ${1}', where);
            take();
            return n;
        }
        const name = c === '&' ? '$&' : `$${n}`;
        const then = src[i + 2] ?? '';
        if (at() === '[' || at() === '{' || (src.startsWith('->', i) && (then === '[' || then === '{'))) {
            const next = at() === '-' ? '->' + then : at();
            refuse(`'${next}' hard after ${name} in a replacement: perl reads an element of its own ${next.endsWith('[') ? '@' : '%'}${c === '&' ? '&' : n} there, or goes through ${name} as a reference (T931, D352); write ${name}\\${next}${c === '&' ? '' : `, or \${${n}}${next}`}`, pos());
        }
        return n;
    };

    // A variable in a double-quoted string, its `$` or `@` just taken at
    // `where` (D92). It is one of a short list of shapes, each hard
    // against its `$` or `@`, or the string is refused: perl takes blanks
    // and a new line before a name (T200), and has thirty variables of
    // its own that are punctuation, some printing nothing in silence
    // (T204). What stands hard after a shape and perl would take into the
    // variable is refused too: `::` (T199), `{`, another `[`, an arrow
    // before `[ { @ $` (T203), and after a bare name a character past
    // ASCII, which goes on with the name if it is a letter, a digit or a
    // mark by perl's tables (T205). After a name in braces nothing is.
    const variable = (sigil: string, where: Pos): Piece => {
        const from = i - 1;
        if (groups && sigil === '$') {
            const n = group(where);
            if (n !== undefined) return { kind: 'group', n, pos: where };
        }
        // `$!` (step 21b; D273). perl reads on into an element of `@!` or
        // `%!`, or through an arrow (T689).
        if (sigil === '$' && at() === '!') {
            take();
            if (at() === '[' || at() === '{' || (src.startsWith('->', i) && (src[i + 2] === '[' || src[i + 2] === '{'))) {
                const next = at() === '-' ? '->' + src[i + 2] : at();
                refuse(`'${next}' hard after $! in a string: perl reads an element of its own @! or %! there, or goes through $! as a reference (D273, T689); write $!\\${next}`, pos());
            }
            return { kind: 'errno', pos: where };
        }
        let open = sigil;
        if (sigil === '$' && at() === '#') {
            if (!isWordStart(src[i + 1] ?? '') && src[i + 1] !== '{' && src[i + 1] !== '$') {
                refuse("after '$#' in a string comes an array's name, or one in braces: write \\$ for the character", where);
            }
            take();
            open = '$#';
        }
        const kind = open === '$' ? 'var' : open === '@' ? 'array' : 'lastindex';
        // A dereference without braces (D330, amending D108), in a string as
        // outside one: `"@$r"`, `"@$r[0, 1]"`, `"$#$r"`, `"$$s"`, and
        // `"$$r[1]"`, which is `$r->[1]` to perl (T246), and the chain after
        // it, `"$$r[1]{k}"`. The name is the reference's alone.
        if (at() === '$' && src[i + 1] === '{') refuse(`${open}\${ in a string: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first`, where);
        if (at() === '$' && src[i + 1] === '$' && (isWordStart(src[i + 2] ?? '') || src[i + 2] === '{')) refuse(`${open}$$ in a string: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first`, where);
        if (at() === '$' && isWordStart(src[i + 1] ?? '')) {
            take();
            if (open === '$') return scalar(where, false, true);
            const name = run(isWord);
            if (name.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, where);
            const shown = src.slice(from, i);
            if (src.startsWith('::', i)) refuse(`'::' hard after ${shown} in a string: perl reads a variable of another package; write ${shown}\\::`, pos());
            const next = src.codePointAt(i) ?? 0;
            if (next > 0x7f && line >= utf8From) {
                refuse(`a character past ASCII (${codePoint(next)}) hard after ${shown} in a string: perl takes a letter, a digit or a mark there into the name; write ${open}{$${name}}`, pos());
            }
            const head: Piece = { kind: 'var', name, pos: where };
            if (open === '@' && at() === '{') {
                refuse(`'{' hard after ${shown} in a string: a slice of a hash through a reference, which is not in a string (D99, D111): join it first; or write ${shown}\\{`, pos());
            }
            const piece: Piece = open === '@' && at() === '[' ? { kind: 'dslice', head, indexes: indexes(true), pos: where }
                : open === '@' ? { kind: 'deref', head, pos: where }
                : { kind: 'deref', head, last: true, pos: where };
            ends(piece, src.slice(from, i));
            return piece;
        }
        const tooLong = (name: string): void => {
            if (name.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, where);
        };
        if (at() === '{') {
            let k = i + 1;
            while (src[k] === ' ') k += 1;
            const inside = src[k] ?? '';
            if (inside === '\\' || inside === '[') {
                refuse(`${open}{${inside} in a string puts code in it, which is cut (D111): work the value out before the string, into a my, and put that in it`, where);
            }
            // The whole container, or the scalar, through a reference (step
            // 13d; D111): in the braces a scalar variable, with subscripts or
            // without, and blanks round it. To perl what stands there is
            // code, and goes on as code does: a blank between a variable and
            // its subscript, or before an arrow, is no end there (`@{$r [0]}`
            // is an element of `@r`), so they are hard together here.
            if (inside === '$') {
                take();
                while (at() === ' ') take();
                const headAt = pos();
                take();
                const head = scalar(headAt, true);
                if (head.kind === 'deref' || head.kind === 'sderef' || head.kind === 'dslice') {
                    refuse(`in a string what stands in ${open}{ ... } is a scalar variable, with subscripts or without (D111): a postfix form there is refused; take the reference into a my first`, headAt);
                }
                while (at() === ' ') take();
                if (at() !== '}') {
                    refuse(i >= src.length || at() === '"' ? `${open}{ ... } in a string that does not close` : `in a string what stands in ${open}{ ... } is a scalar variable, with subscripts or without (D111): take the reference into a my first`, i >= src.length || at() === '"' ? where : pos());
                }
                take();
                const piece: Piece = open === '$' ? { kind: 'sderef', head, pos: where } : open === '@' ? { kind: 'deref', head, pos: where } : { kind: 'deref', head, last: true, pos: where };
                ends(piece, src.slice(from, i));
                return piece;
            }
            if (!isWordStart(inside)) {
                refuse(`in a string what stands in ${open}{ ... } is a scalar variable, with subscripts or without (D111), or a name hard against both braces, ${open}{name}`, where);
            }
            const hard = (): never => refuse(`in a string a name in braces is hard against both of them: ${open}{name}`, where);
            take();
            if (!isWordStart(at())) hard();
            const name = run(isWord);
            if (at() === '[') refuse(`${open}{${name}[...]} in a string: perl warns that it is ambiguous; write ${open}${name}[...]`, where);
            if (at() !== '}' && at() !== ' ' && i < src.length && at() !== '"') {
                refuse(`in a string what stands in ${open}{ ... } is a scalar variable, with subscripts or without (D111), or a name hard against both braces, ${open}{name}`, where);
            }
            if (at() !== '}') hard();
            take();
            if (kind === 'array' && name === '_') refuse('@_ is not in the language: a sub has a signature (D17)', where);
            tooLong(name);
            return { kind, name, pos: where };
        }
        if (!isWordStart(at())) {
            // A digit or a match punctuation after `$` is a capture variable
            // the writer wanted, and \$ would print a dollar sign instead (D228).
            const c = at();
            if (sigil === '$' && c !== '' && (isDigit(c) || c === '&' || c === '`' || c === "'" || c === '+')) {
                refuse(`$${c} in a double-quoted string: a variable a match sets, is not in the language: a match where a list is wanted gives what it captured, my ($x) = $s =~ /(l+)/; (D228, T554)`, where);
            }
            refuse(sigil === '$'
                ? "'$' in a double-quoted string begins a variable, and no name is hard against it: write \\$ for the character"
                : "'@' in a double-quoted string begins an array, and no name is hard against it: write \\@ for the character", where);
        }
        if (kind === 'var') {
            const piece = scalar(where, false);
            if (piece.kind === 'deref' || piece.kind === 'sderef' || piece.kind === 'dslice') ends(piece, src.slice(from, i));
            return piece;
        }
        const name = run(isWord);
        if (kind === 'array' && name === '_') refuse('@_ is not in the language: a sub has a signature (D17)', where);
        tooLong(name);
        const braced = `${open}{${name}}`;
        let piece: Piece = { kind, name, pos: where };
        if (at() === '[' && kind === 'array') piece = { kind: 'slice', name, indexes: indexes(true), pos: where };
        const shown = src.slice(from, i);
        const named = piece.kind !== 'slice';
        const or = (after: string): string => (named ? `${braced}${after} or ` : '');
        if (src.startsWith('::', i)) refuse(`'::' hard after ${shown} in a string: perl reads a variable of another package; write ${or('::')}${shown}\\::`, pos());
        if (at() === '{') {
            refuse(piece.kind === 'slice' || piece.kind === 'array'
                ? `'{' hard after ${shown} in a string: a slice of a hash, to perl, which is not in a string (D99): join it first; or write ${or('{')}${shown}\\{`
                : `'{' hard after ${shown} in a string: perl reads on, and does not compile it; write ${shown}\\{`, pos());
        }
        if (at() === '[') refuse(`'[' hard after ${shown} in a string: another index, to perl; write ${shown}\\[`, pos());
        const then = src[i + 2] ?? '';
        if (src.startsWith('->', i) && then !== '' && '[{@$'.includes(then)) {
            refuse(`'->${then}' hard after ${shown} in a string: a dereference of what that gives, to perl, which is no reference; write ${shown}\\->${then}`, pos());
        }
        const next = src.codePointAt(i) ?? 0;
        if (named && next > 0x7f && line >= utf8From) {
            refuse(`a character past ASCII (${codePoint(next)}) hard after ${shown} in a string: perl takes a letter, a digit or a mark there into the name; write ${braced}`, pos());
        }
        return piece;
    };

    // A key in a string (D99), its brace next: a word or a scalar variable,
    // hard against both braces. To perl what stands there is code, as an
    // index is: blanks, quotes, calls, arithmetic.
    const key = (): Key => {
        take();
        const keyAt = pos();
        let found: Key;
        if (at() === '$') {
            take();
            // In a replacement a group is a scalar as a variable is
            // (step 20c, D364): `$h{$1}`.
            if (groups && (isDigit(at()) || at() === '&')) found = { kind: 'group', n: group(keyAt)!, pos: keyAt };
            else {
                if (!isWordStart(at())) refuse(KEY, keyAt);
                found = { kind: 'var', name: run(isWord), pos: keyAt };
            }
        } else {
            if (!isWordStart(at())) refuse(KEY, keyAt);
            found = { kind: 'word', text: run(isWord) };
        }
        if (at() !== '}') refuse(KEY, i >= src.length || at() === '"' ? keyAt : pos());
        take();
        const name = found.kind === 'var' ? found.name : found.kind === 'word' ? found.text : '';
        if (name.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, keyAt);
        return found;
    };

    // A scalar variable in a string, its `$` just taken at `where` and its
    // name next, and what perl goes on to take with it: an element of the
    // array or the hash of its name, `$a[0]`, `$h{k}`; then, from step 13d
    // (D111, T247), a chain of subscripts, each after an arrow, or hard
    // after the subscript before it with the arrow left out; and last, if
    // it comes, one postfix form, `->@*`, `->$#*`, `->$*` or a slice,
    // `->@[...]`. To perl the chain goes on while `[`, `{`, or an arrow
    // before `[`, `{`, `@` or `$` is hard after it; past anything else it
    // is text. Each index is one D91 allows and each key one D99 does.
    // `inner`: in the braces of `@{ ... }`, where what follows is the
    // caller's. `through`: the name came after `$$` (D330), and is a
    // reference's: a subscript hard after it is the first link of a chain,
    // `$$r[0]` being `$r->[0]`, and with none it is the scalar through it.
    const scalar = (where: Pos, inner: boolean, through = false): Piece => {
        const from = i - 1;
        if (!isWordStart(at())) refuse(`in a string what stands in braces after a sigil is a scalar variable, with subscripts or without (D111): take the reference into a my first`, where);
        const name = run(isWord);
        if (name.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, where);
        if (name === '_' && !through && (at() === '[' || at() === '{')) refuse(`$_${at()} is an element of perl's own @_ or %_, which are not in the language`, where);
        let piece: Piece = { kind: 'var', name, pos: where };
        if (through) {
            const shown = '$$' + name;
            if (src.startsWith('::', i)) refuse(`'::' hard after ${shown} in a string: perl reads a variable of another package; write ${shown}\\::`, pos());
            const next = src.codePointAt(i) ?? 0;
            if (next > 0x7f && line >= utf8From) {
                refuse(`a character past ASCII (${codePoint(next)}) hard after ${shown} in a string: perl takes a letter, a digit or a mark there into the name; write \${ $${name} }`, pos());
            }
            if (at() !== '[' && at() !== '{') {
                const sd: Piece = { kind: 'sderef', head: piece, pos: where };
                ends(sd, shown);
                return sd;
            }
        } else if (at() === '{') piece = { kind: 'helem', name, key: key(), pos: where };
        else if (at() === '[') piece = { kind: 'elem', name, index: indexes(false)[0]!, pos: where };
        // (A variable with a bracket hard after it was an element above, so
        // a bracket here follows a subscript.)
        for (;;) {
            if (src.startsWith('->[', i) || at() === '[') {
                if (at() === '-') { take(); take(); }
                piece = { kind: 'chain', head: piece, index: indexes(false)[0]!, pos: where };
            } else if (src.startsWith('->{', i) || at() === '{') {
                if (at() === '-') { take(); take(); }
                piece = { kind: 'chain', head: piece, key: key(), pos: where };
            } else {
                break;
            }
        }
        const shown = src.slice(from, i);
        if (src.startsWith('->@*', i)) {
            take(); take(); take(); take();
            return { kind: 'deref', head: piece, pos: where };
        }
        if (src.startsWith('->$#*', i)) {
            for (let n = 0; n < 5; n++) take();
            return { kind: 'deref', head: piece, last: true, pos: where };
        }
        if (src.startsWith('->$*', i)) {
            take(); take(); take(); take();
            return { kind: 'sderef', head: piece, pos: where };
        }
        if (src.startsWith('->@[', i)) {
            take(); take(); take();
            return { kind: 'dslice', head: piece, indexes: indexes(true), pos: where };
        }
        if (src.startsWith('->@{', i)) {
            refuse(`'->@{' hard after ${shown} in a string: a slice of a hash through a reference, which is not in a string (D99, D111): join it first; or write ${shown}\\->@{`, pos());
        }
        const then = src[i + 2] ?? '';
        if (src.startsWith('->', i) && (then === '@' || then === '$')) {
            refuse(`'->${then}' hard after ${shown} in a string: perl reads on, into a dereference or a variable after the arrow, and the language takes ->@*, ->$#*, ->$* and ->@[...] there (D111); write ${shown}\\->${then}`, pos());
        }
        if (inner) return piece;
        // (After a hash's element `::` is text, to perl, T227, and after a
        // chain, step 13d; after an array's element it stays refused, D92.)
        if (piece.kind === 'elem' && src.startsWith('::', i)) refuse(`'::' hard after ${shown} in a string: perl reads a variable of another package; write ${shown}\\::`, pos());
        if (piece.kind === 'var') {
            const braced = `\${${name}}`;
            if (src.startsWith('::', i)) refuse(`'::' hard after ${shown} in a string: perl reads a variable of another package; write ${braced}:: or ${shown}\\::`, pos());
            const next = src.codePointAt(i) ?? 0;
            if (next > 0x7f && line >= utf8From) {
                refuse(`a character past ASCII (${codePoint(next)}) hard after ${shown} in a string: perl takes a letter, a digit or a mark there into the name; write ${braced}`, pos());
            }
        }
        return piece;
    };

    // After a whole container, a scalar or a slice through a reference in
    // a string, its last character just taken: to perl the braces of `@{
    // ... }` and the rest go on into a subscript, or an arrow before one,
    // and after a postfix form it is text (T253). Either way a subscript
    // there is refused (D114).
    const ends = (piece: Piece, shown: string): void => {
        const then = src[i + 2] ?? '';
        const after = at() === '[' || at() === '{' ? at() : src.startsWith('->', i) && then !== '' && '[{@$'.includes(then) ? `->${then}` : '';
        if (after !== '') {
            const what = piece.kind === 'dslice' ? 'a slice' : piece.kind === 'sderef' ? 'the scalar through a reference' : (piece as { last?: true }).last ? 'a last index through a reference' : 'the whole array through a reference';
            refuse(`'${after}' hard after ${shown} in a string: a subscript after ${what} is refused (D114; perl reads on after braces, and after a postfix form it is text); write ${shown}\\${after}`, pos());
        }
    };

    // The text and the pieces of a string that interpolates, with its case
    // escapes (step 16d, D256). perl's rules for them nest and replace one
    // another; the language takes a plain subset: `\U`, `\L` and `\Q`
    // each begin a run to `\E` or the end of the string, and another of
    // them inside one is refused; `\u` and `\l` cover all that follows
    // them to the end of the string, as perl's do (`"\u${x}d"` with `$x`
    // empty is `D`), and may stand first in a run: perl reads `\L\u` as
    // `\u\L` and `\U\l` as `\l\U`, and any other is in the run and ends
    // with it (T677); anywhere else in a run they are refused. Outside a run
    // they nest, each over all that follows it (`"\u\lABC"` is `ABC`).
    // `\E` with no run open is refused (perl warns),
    // and `\F` is not in the language.
    type CaseFrame = { op?: 'uc' | 'lc' | 'ucfirst' | 'lcfirst' | 'quotemeta'; run: boolean; pieces: Piece[]; value: string; pos: Pos };
    const casing = (start: Pos) => {
        const stack: CaseFrame[] = [{ run: false, pieces: [], value: '', pos: start }];
        let used = false;
        const top = (): CaseFrame => stack.at(-1)!;
        const flush = (f: CaseFrame): void => {
            if (f.value !== '') f.pieces.push({ kind: 'text', value: f.value });
            f.value = '';
        };
        const close = (): void => {
            const f = stack.pop()!;
            flush(f);
            const parent = top();
            flush(parent);
            parent.pieces.push({ kind: 'case', op: f.op!, pieces: f.pieces, pos: f.pos });
        };
        const run = (): CaseFrame | undefined => stack.find(f => f.run);
        const empty = (f: CaseFrame): boolean => f.value === '' && f.pieces.length === 0;
        return {
            text: (s: string): void => { top().value += s; },
            piece: (p: Piece): void => {
                flush(top());
                top().pieces.push(p);
            },
            // Whether the escape at `where`, its letter `c` next, is a case
            // escape; if it is, it is taken.
            escape: (c: string, where: Pos): boolean => {
                if (!'ULQEulF'.includes(c) || c === '') return false;
                take();
                used = true;
                if (c === 'F') refuse('\\F, the fold case, is not in the language: lc says it for most strings, and perl folds some characters to more than one (D256)', where);
                if (c === 'E') {
                    if (run() === undefined) refuse('\\E with no \\U, \\L or \\Q before it to end: perl warns that it is useless', where);
                    // A `\u` or `\l` in a run ends with it (T677). With
                    // nothing after it before the `\E`, perl's answer is
                    // its own (`"\U\u\Eabc"` is `ABC`).
                    if (!top().run && empty(top())) {
                        refuse(`\\E hard after \\${top().op === 'ucfirst' ? 'u' : 'l'} in a run: perl's answer for it is its own (T677); take the \\${top().op === 'ucfirst' ? 'u' : 'l'} out`, where);
                    }
                    while (!top().run) close();
                    close();
                    return true;
                }
                if (c === 'U' || c === 'L' || c === 'Q') {
                    const open = run();
                    if (open !== undefined) refuse(`\\${c} inside a \\${open.op === 'uc' ? 'U' : open.op === 'lc' ? 'L' : 'Q'} that has not ended: perl's rules for these are its own; end the first with \\E`, where);
                    stack.push({ op: c === 'U' ? 'uc' : c === 'L' ? 'lc' : 'quotemeta', run: true, pieces: [], value: '', pos: where });
                    return true;
                }
                // \u and \l.
                const op = c === 'u' ? 'ucfirst' : 'lcfirst';
                const open = run();
                if (open !== undefined) {
                    // First in a run, and the run the last thing open.
                    if (top() !== open || !empty(open)) refuse(`\\${c} inside a run of \\U, \\L or \\Q, after its start: perl's rules for these are its own; put it before the run`, where);
                    // `\L\u` is `\u\L` to perl, and `\U\l` is `\l\U`: those
                    // two and no others (T677), and then the `\u` or `\l`
                    // goes on past the run's `\E`. Any other is in the run,
                    // and ends with it.
                    if ((open.op === 'lc' && c === 'u') || (open.op === 'uc' && c === 'l')) {
                        stack.pop();
                        flush(top());
                        stack.push({ op, run: false, pieces: [], value: '', pos: where }, open);
                    } else {
                        stack.push({ op, run: false, pieces: [], value: '', pos: where });
                    }
                    return true;
                }
                flush(top());
                stack.push({ op, run: false, pieces: [], value: '', pos: where });
                return true;
            },
            // The string's text, or its pieces when it has a variable or a
            // case escape in it.
            finish: (): { value: string; pieces?: Piece[] } => {
                while (stack.length > 1) close();
                const root = stack[0]!;
                if (!used && root.pieces.length === 0) return { value: root.value };
                flush(root);
                return { value: '', pieces: root.pieces };
            },
        };
    };

    // A string literal. In single quotes a backslash is itself, except
    // before a backslash or the quote. In double quotes it begins an
    // escape, and a `$` or an `@` begins a variable (step 11a).
    const string = (start: Pos): Token => {
        const from = i;
        const quote = take();
        const b = casing(start);
        for (;;) {
            if (i >= src.length) refuse(`a string that never ends: it begins with ${quote} here`, start);
            const where = pos();
            const c = take(true);
            if (c === quote) break;
            if (c !== '\\') {
                if (quote === '"' && (c === '$' || c === '@')) {
                    b.piece(variable(c, where));
                    continue;
                }
                b.text(c);
            } else if (quote === '"') {
                if (!b.escape(at(), where)) b.text(escape(where));
            } else {
                b.text(at() === '\\' || at() === "'" ? take() : '\\');
            }
        }
        const made = b.finish();
        if (made.pieces === undefined) return { kind: 'str', text: src.slice(from, i), value: made.value, pos: start };
        return { kind: 'str', text: src.slice(from, i), value: '', pos: start, pieces: made.pieces };
    };

    // Whether a statement may begin after the last token (step 16d): at the
    // start, after a `;` that is not in a `for`'s brackets, and after a
    // block's braces, either one, but not the closing one of a block that
    // stands in an expression (`do { } while`, `map { } LIST`: T674).
    const statementMayBegin = (): boolean => {
        const last = tokens.at(-1);
        if (heredoc !== undefined) return false;
        // A `;` with a round bracket open nearest is a `for`'s, and no
        // statement begins after it (T674).
        if (last?.kind === ';') {
            const open: string[] = [];
            for (const t of tokens) {
                if (t.kind === '(' || t.kind === '{' || t.kind === '[') open.push(t.kind);
                else if (t.kind === ')' || t.kind === '}' || t.kind === ']') open.pop();
            }
            return open.at(-1) !== '(';
        }
        return last === undefined
            || ((last.kind === '}' || last.kind === '{') && last.subscript !== true && last.anon !== true && last.deref !== true && last.sub !== true && last.inline !== true);
    };

    // Whether the last token ends a value, so that an operator comes next.
    // `true`, `false` and `undef` are values too, and so is a `++` or `--`
    // that came after a variable.
    const afterValue = (): boolean => {
        const last = tokens.at(-1);
        if (last?.kind === 'op' && stepOp(last.text)) {
            const target = tokens.at(-2);
            // (And the scalar through a reference, step 13c.)
            return target?.kind === 'var' || target?.kind === ']' || (target?.kind === '}' && (target.subscript === true || target.deref === true))
                || (target?.kind === 'op' && target.text === '->$*');
        }
        // (A handle after `print` is followed by its list, step 21b.)
        if (last?.kind === 'var' && last.handle === true) return false;
        // (A transliteration and a substitution are values, steps 20a and
        // 20c, but for an /e's token, after which its code begins; and in
        // that code `$1`.)
        if (last?.kind === 'subst') return !last.code;
        return last?.kind === 'int' || last?.kind === 'num' || last?.kind === 'str' || last?.kind === 'qw' || last?.kind === 'match' || last?.kind === ')' || last?.kind === 'var' || last?.kind === 'readline'
            || last?.kind === 'trans' || last?.kind === 'substEnd' || last?.kind === 'group'
            || last?.kind === ']' || last?.kind === 'array' || last?.kind === 'lastindex' || last?.kind === 'hash'
            || (last?.kind === '}' && (last.subscript === true || last.anon === true || last.deref === true || last.sub === true))
            || (last?.kind === 'op' && WHOLE.has(last.text))
            || (last?.kind === 'word' && (NAMES.get(last.text)?.kind === 'constant' || NAMES.get(last.text)?.kind === 'cursub' || NAMES.get(last.text)?.kind === 'curclass' || NAMES.get(last.text)?.kind === 'term' || NAMES.get(last.text)?.kind === 'errno'))
            // A class's name after `isa` (step 17a), or a role's after
            // `does` (step 17b): an operator comes next.
            || (last?.kind === 'word' && tokens.at(-2)?.kind === 'op' && (tokens.at(-2)!.text === 'isa' || tokens.at(-2)!.text === 'does'))
            // A method's name after its arrow (step 17a): an operator comes
            // next, as perl has it, `$p->m - 1`.
            || (last?.kind === 'word' && isArrow(tokens.at(-2)));
    };
    const afterAttribute = (): boolean => {
        const [a, b] = [tokens.at(-1), tokens.at(-2)];
        return a?.kind === 'word' && ['param', 'reader', 'writer'].includes(a.text) && b?.kind === ':';
    };
    const bareUnary = (t: Token | undefined): boolean => {
        const name = t?.kind === 'word' ? NAMES.get(t.text) : undefined;
        return name?.kind === 'unary' && name.bare !== undefined;
    };
        const isArrow = (t: Token | undefined): boolean => t?.kind === 'op' && (t.text === '->' || t.text === '->&');
    // Whether the word that begins here is a name and nothing else (step
    // 17a): a method's, after its arrow or after `method`, or an
    // attribute's argument, `:reader(x)`; there no word is an operator, a
    // quote or a version.
    const nameNext = (): boolean => {
        const [a, b, c] = [tokens.at(-1), tokens.at(-2), tokens.at(-3)];
        return isArrow(a) || (a?.kind === 'word' && a.text === 'method')
            || (a?.kind === '(' && b?.kind === 'word' && ['param', 'reader', 'writer', 'isa', 'does'].includes(b.text) && c?.kind === ':');
    };

    // Whether a brace that is no hash's key opens a new hash: where a value
    // may begin it does, as perl has it, and where a statement may begin it
    // is a block (D113). After a value it is a block too, which the parser
    // refuses where it has to (`$x {`). After a word it is a hash only
    // where the word takes a value: `return`, a named unary operator, a
    // function, `join` and `reverse`, and `say` and `print`, where the
    // parser refuses it; after any other word (`map`, `sort`, `else`, a
    // sub's name) a block.
    const opensHash = (): boolean => {
        const last = tokens.at(-1);
        if (last === undefined || afterValue()) return false;
        if (last.kind === 'op' || last.kind === '(' || last.kind === '[' || last.kind === ',' || last.kind === '?' || last.kind === ':') return true;
        if (last.kind === '{') return braces.at(-1) !== 'block';
        if (last.kind === 'word') {
            const kind = NAMES.get(last.text)?.kind;
            return kind === 'return' || kind === 'unary' || kind === 'function' || kind === 'listop' || kind === 'statement';
        }
        return false;
    };

    // Where the blanks from `k` on end: spaces and tabs, and with `lines`
    // the ends of lines and comments too.
    const past = (k: number, lines: boolean): number => {
        for (;;) {
            const ch = src[k] ?? '';
            if (ch === ' ' || ch === '\t' || (lines && ch === '\n')) k += 1;
            else if (lines && ch === '#') k = src.indexOf('\n', k) < 0 ? src.length : src.indexOf('\n', k);
            else return k;
        }
    };
    // Where the word that starts at `k` ends.
    const wordEnd = (k: number): number => {
        while (k < src.length && isWord(src[k]!)) k += 1;
        return k;
    };
    // `@{`, `%{` or `$#{` where a value may begin, the sigil taken and the
    // brace next: the whole container through a reference (step 13b; D108).
    // What is in the braces is an expression of one value. A word alone
    // there is a variable's name to perl, `@{true}` being `@true`, and `{`
    // first is a block it does not compile (T254, D114).
    // `${ EXPR }`, the scalar through a reference, is read the same way
    // (step 13c).
    const cast = (sigil: '@' | '%' | '$#' | '$', start: Pos): void => {
        push({ kind: 'cast', text: sigil, pos: start });
        const brace = pos();
        braces.push(sigil === '$' ? 'sderef' : 'deref');
        push({ kind: '{', text: take(), pos: brace, deref: true });
        const first = past(i, true);
        if (src[first] === '}') refuse(`${sigil}{} has nothing in its braces: perl does not compile it`, brace);
        if (src[first] === '{') refuse(`'{' first in the braces of ${sigil}{ ... }: perl takes it for a block, and does not compile it; write ${sigil}{ +{ ... } }`, brace);
        if (isWordStart(src[first] ?? '') && src[past(wordEnd(first), true)] === '}') {
            refuse(`a word alone in ${sigil}{ ... } is the name of a variable, to perl (${sigil}{${src.slice(first, wordEnd(first))}} is ${sigil}${src.slice(first, wordEnd(first))}): D114 refuses it; name a variable, ${sigil}{ $r }`, brace);
        }
    };

    // A dereference with no braces (D330, amending D108), the sigil taken
    // and the `$` next: `@$r`, `%$r`, `$#$r` and `$$r`, and with a
    // subscript hard after, `@$r[...]`, `@$r{...}`, `$$r[...]`, `$$r{...}`.
    // perl reads each as the arrow form, the name the reference's alone
    // (`$$r[0]` is `$r->[0]`, T246), and so they are lexed as those tokens:
    // the variable, then the arrow. A third sigil (`@$$r`, `$$$r`) is
    // going on through the scalar a reference holds, which `->$*->` is not
    // here either.
    const bareDeref = (sigil: '@' | '%' | '$#' | '$', start: Pos): void => {
        const spelled = sigil === '$' ? '$r->[...], $r->{...} or $r->$*' : `$r->${sigil}*`;
        const at$ = pos();
        take();
        if (at() === '$' || at() === '{') {
            refuse(`${sigil}$${at()}: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first, my $s = $r->$*; ${sigil === '$' ? '$s->$*' : `${sigil}$s`}`, start);
        }
        if (!isWordStart(at())) refuse(`after '${sigil}$' comes the name of a scalar variable that holds a reference: ${sigil}$r, which is ${spelled}`, start);
        const name = run(isWord);
        if (name.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, start);
        if (src.startsWith('::', i)) refuse(`'::' hard after ${sigil}$${name}: perl reads a variable of another package; write $${name}->...`, start);
        const shown = `${sigil}$${name}`;
        push({ kind: 'var', text: '$' + name, name, pos: at$ });
        const arrowAt = pos();
        const sub = at() === '[' || at() === '{';
        if (sub && sigil === '%') refuse(`${shown}${at() === '[' ? '[...]' : '{...}'}: a slice of keys and values is cut (D108)`, start);
        if (sub && sigil === '$#') refuse(`a subscript after ${shown}: perl does not compile it`, start);
        if (sub) {
            // `@$r[...]` is `$r->@[...]`, a slice; `$$r[...]` is `$r->[...]`.
            push({ kind: 'op', text: sigil === '@' ? '->@' : '->', pos: arrowAt });
            return;
        }
        const whole = sigil === '@' ? '->@*' : sigil === '%' ? '->%*' : sigil === '$#' ? '->$#*' : '->$*';
        push({ kind: 'op', text: whole, pos: arrowAt });
        const after = past(i, true);
        // perl reads a subscript after the blank (`@$r [0]` is a slice,
        // `$$r [0]` an element), and an arrow after an array through a
        // reference dies or does not compile.
        if (src[after] === '[' || src[after] === '{') refuse(`a blank between ${shown} and its subscript: perl reads on into the subscript; write it hard against, ${shown}${src[after] === '[' ? '[...]' : '{...}'}`, start);
        if (src.startsWith('->', after)) {
            refuse(sigil === '$'
                ? `an arrow after ${shown}: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first, my $s = $${name}->$*; $s->...`
                : `an arrow after ${shown}: perl does not compile it, or dies; take the element through the reference itself, $${name}->[...]`, start);
        }
        // perl takes `$$s` first after `say`, `print` or `printf` for a file
        // handle when what follows the blank after it begins a value, as it
        // does `$s` (T26, D278): `print $$s "a"` writes "a" to it.
        if (sigil === '$' && isBlank(at())) {
            let before = tokens.length - 3;
            while (tokens[before]?.kind === '(') before -= 1;
            const lop = tokens[before];
            if (lop?.kind === 'word' && NAMES.get(lop.text)?.kind === 'statement') {
                const a = src[after] ?? '';
                const b = src[after + 1] ?? '';
                const word = isWordStart(a) ? src.slice(after, wordEnd(after)) : '';
                const begins = a === '"' || a === "'" || isDigit(a) || a === '$' || a === '@' || a === '\\' || a === '(' || a === '[' || a === '{' || (a === '<' && (b === '<' || b === '$' || isWordStart(b)))
                    || (a === '!' && b !== '=' && b !== '~') || (word !== '' && !HANDLE_NOT.has(word));
                if (begins) refuse(`${lop.text} ${shown} ...: perl takes ${shown} for a file handle here (T26, D278); write ${lop.text} {${shown}} ... for a handle, or ${lop.text} $${name}->$*, ... for its value`, start);
            }
        }
    };

    // A word that is a string: the next characters, taken.
    const bare = (): void => {
        const start = pos();
        const text = run(isWord);
        if (text.length > NAME_MAX_LENGTH) refuse(`a word of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, start);
        push({ kind: 'str', text, value: text, pos: start, bare: true });
    };

    // ---- step 16a: `q`, `qq`, `qw` and heredocs (D121 to D123)

    // Where perl's string ends, the opening bracket just before `from`:
    // brackets of its kind nest, and a backslash takes the character
    // after it with it. perl finds the end first and reads what is
    // between after, so this does too.
    const closing = (from: number, open: string, close: string, start: Pos, shown: string): number => {
        let depth = 1;
        for (let k = from; k < src.length; k++) {
            const ch = src[k]!;
            if (ch === '\\') k += 1;
            else if (ch === open) depth += 1;
            else if (ch === close && --depth === 0) return k;
        }
        return refuse(`${shown} that never ends: it begins here`, start);
    };

    // The characters from here to `end`, as a string. With `interpolate`
    // they are a double-quoted string's, its escapes and its variables
    // exactly (D43, D91 to D99); otherwise each is itself, but that a
    // backslash before one of `backslashed` is taken away. `indent` is
    // what a `<<~` heredoc takes off the start of each line. `brackets`:
    // a `qq`'s own, before which perl takes a backslash away before it
    // interpolates, so that `qq[$x\[0\]]` is an element (T278).
    const body = (end: number, interpolate: boolean, backslashed: string, indent: string, brackets = ''): { value: string; pieces?: Piece[] } => {
        const b = casing(pos());
        let lineStart = true;
        const inside = (): void => {
            if (i > end) refuse('what stands in this string runs past its end: perl ends the string first, and does not compile the rest', pos());
        };
        while (i < end) {
            if (lineStart && indent !== '') {
                lineStart = false;
                if (src.startsWith(indent, i)) {
                    for (let n = 0; n < indent.length; n++) take();
                    continue;
                }
                if (at() !== '\n') refuse("a line of a <<~ heredoc that does not begin with the blanks before its terminator: perl dies (T263)", pos());
            }
            const where = pos();
            const c = take(true);
            lineStart = c === '\n';
            if (interpolate && (c === '$' || c === '@')) {
                b.piece(variable(c, where));
                inside();
            } else if (c === '\\' && interpolate) {
                if (brackets.includes(at()) && replacing) refuse(`a backslash before '${at()}' in a replacement between those brackets: perl takes it away before it reads the variables, so that what follows can go on with one (T929, D352); write the replacement between other brackets, or between slashes`, where);
                if (brackets.includes(at())) refuse(`a backslash before '${at()}' in a qq with that bracket: perl takes it away before it reads the variables, so that what follows can go on with one (T278); write the string with other brackets`, where);
                // perl reads `\1` to `\9` with no digit after for the group,
                // and warns (T933); in a string it is a character.
                if (replacing && at() >= '1' && at() <= '9' && !isDigit(src[i + 1] ?? '')) refuse(`\\${at()} in a replacement: perl reads it as $${at()}, and warns that it is better written so (T933, D352); write $${at()}`, where);
                if (!b.escape(at(), where)) b.text(escape(where));
                inside();
            } else if (c === '\\' && i < end && backslashed.includes(at())) {
                b.text(take(true));
            } else {
                b.text(c);
            }
        }
        return b.finish();
    };

    // `q(...)`, `qq(...)` and `qw(...)`, with any of the four brackets
    // hard against the word (D121); the word is next.
    const BRACKETS: Readonly<Record<string, string>> = { '(': ')', '[': ']', '{': '}', '<': '>' };
    const BRACKETS_OPEN: Readonly<Record<string, string>> = { ')': '(', ']': '[', '}': '{', '>': '<' };
    const quoteLike = (start: Pos): void => {
        const from = i;
        const word = run(isWord);
        const open = at();
        const close = BRACKETS[open];
        if (close === undefined) {
            refuse(`${word} takes a bracket hard against it, and no other delimiter: ${word}(...), ${word}[...], ${word}{...} or ${word}<...> (D121)`, start);
        }
        const end = closing(i + 1, open, close, start, `${word}${open}...${close}`);
        take();
        if (word === 'qw') {
            // The words between blanks (D122). perl warns of a comma and
            // a `#` in one, and a backslash there is taken away before a
            // bracket and kept anywhere else (T261).
            const words: string[] = [];
            let w = '';
            while (i < end) {
                const where = pos();
                const ch = take(true);
                if (isBlank(ch)) {
                    if (w !== '') words.push(w);
                    w = '';
                    continue;
                }
                if (ch === ',') refuse('a comma in qw(...): perl warns that it may be meant to separate the words, and keeps it in one', where);
                if (ch === '#') refuse("a '#' in qw(...): perl warns that it may be meant for a comment, and keeps it in a word", where);
                if (ch === '\\') refuse('a backslash in qw(...): perl keeps it, or takes it away before a bracket (T261); write the list in quotes', where);
                w += ch;
            }
            if (w !== '') words.push(w);
            take();
            push({ kind: 'qw', text: src.slice(from, i), words, pos: start });
            return;
        }
        const read = body(end, word === 'qq', word === 'q' ? '\\' + open + close : '', '', word === 'qq' ? open + close : '');
        take();
        push(read.pieces === undefined
            ? { kind: 'str', text: src.slice(from, i), value: read.value, pos: start }
            : { kind: 'str', text: src.slice(from, i), value: '', pos: start, pieces: read.pieces });
    };

    // ---- step 19: a pattern (D227)

    // `/.../` where a value may begin, or `m` and one of the four brackets
    // hard against it; `withM`: the `m` is next. perl finds the end first,
    // a backslash taking the character after it with it, and reads what is
    // between after; so does this, and regex.ts reads it. The flags are
    // the letters hard after it.
    const pattern = (start: Pos, withM: boolean): void => {
        const from = i;
        if (withM) take();
        const open = take();
        const close = open === '/' ? '/' : BRACKETS[open]!;
        let end = -1;
        if (open === '/') {
            for (let k = i; k < src.length; k++) {
                if (src[k] === '\\') k += 1;
                else if (src[k] === '/') { end = k; break; }
            }
            if (end < 0) refuse('a pattern that never ends: it begins here', start);
        } else {
            end = closing(i, open, close, start, `m${open}...${close}`);
        }
        const bodyPos = pos();
        const bodyFrom = i;
        while (i < end) take(true);
        const body = src.slice(bodyFrom, end);
        take();
        const flagsPos = pos();
        const flags = run(isWord);
        push({ kind: 'match', text: src.slice(from, i), body, bodyPos, flags, flagsPos, pos: start });
    };

    // ---- step 20a: a transliteration (D351, D358)

    // `tr` or `y` and its two lists, the word next. The delimiters are `/`,
    // or two parts in brackets with blanks and newlines between (D227's
    // rule, T901); a part's end is found as perl finds it, a backslash
    // taking the character after it with it and a bracket counted in the
    // raw text, and what is between is read after, by trans.ts (T936).
    const transliteration = (start: Pos): void => {
        const from = i;
        const word = run(isWord);
        const open = at();
        const part = (open: string, close: string): { text: string; at: Pos } => {
            take();
            const at = pos();
            const bodyFrom = i;
            let end = -1;
            if (open === '/') {
                for (let k = i; k < src.length; k++) {
                    if (src[k] === '\\') k += 1;
                    else if (src[k] === '/') { end = k; break; }
                }
                if (end < 0) refuse(`a ${word} that never ends: it begins here`, start);
            } else {
                end = closing(i, open, close, start, `${word}${open}...${close}`);
            }
            while (i < end) take(true);
            return { text: src.slice(bodyFrom, end), at };
        };
        let search: { text: string; at: Pos }, replacement: { text: string; at: Pos };
        if (open === '/') {
            search = part('/', '/');
            // The middle `/` ends the first part and begins the second.
            replacement = part('/', '/');
            take();
        } else if (BRACKETS[open] !== undefined) {
            search = part(open, BRACKETS[open]!);
            take();
            while (isBlank(at())) take();
            if (at() === '#') refuse(`a '#' between the two parts of a ${word}: perl takes it for the second part's delimiter when it is hard against the first, and for a comment after a blank (T937); write the second part in brackets`, pos());
            const second = at();
            if (BRACKETS[second] === undefined) refuse(`a ${word} whose first part is in brackets takes its second in brackets too: ${word}{...}{...} (D227's rule)`, pos());
            replacement = part(second, BRACKETS[second]!);
            take();
        } else {
            return refuse(`${word}${open}...: a ${word}'s delimiters are '/' and, around each part, a bracket (D227's rule, T901): ${word}/.../.../ or ${word}{...}{...}`, start);
        }
        const flagsPos = pos();
        const flags = run(isWord);
        push({ kind: 'trans', text: src.slice(from, i), word, search: search.text, searchPos: search.at, replacement: replacement.text, replacementPos: replacement.at, flags, flagsPos, pos: start });
    };

    // ---- step 20c: a substitution (D351 to D355)

    // `s` and its two parts, the `s` next. The delimiters are `/`, or two
    // parts in brackets with blanks and newlines between and no `#` (T901,
    // T937); each part's end is found as perl finds it, a backslash taking
    // the character after it with it and a bracket counted in the raw text
    // (T936), and what is between is read after. The replacement is a
    // double-quoted string's text, `$1` to `$9` and `$&` in it the match's
    // (D352); under /e it is code, read in place as the tokens that follow
    // this one, to a `substEnd` where its closing delimiter stands (D353).
    // perl takes a backslash before the delimiter out of that code before
    // it reads it (T930), and every other backslash stays: here such a
    // backslash is refused, the code being read where it stands.
    const substitution = (start: Pos): void => {
        const from = i;
        take();
        const open = at();
        const ends = (close: string): number => {
            if (close === '/') {
                for (let k = i; k < src.length; k++) {
                    if (src[k] === '\\') k += 1;
                    else if (src[k] === '/') return k;
                }
                return refuse('an s/// that never ends: it begins here', start);
            }
            return closing(i, BRACKETS_OPEN[close]!, close, start, `s${BRACKETS_OPEN[close]}...${close}`);
        };
        if (open !== '/' && BRACKETS[open] === undefined) {
            refuse(`s${open}...: an s///'s delimiters are '/' and, around each part, a bracket (D227's rule, T901): s/.../.../ or s{...}{...}`, start);
        }
        take();
        const bodyPos = pos();
        const bodyFrom = i;
        const bodyEnd = ends(open === '/' ? '/' : BRACKETS[open]!);
        while (i < bodyEnd) take(true);
        const written = src.slice(bodyFrom, bodyEnd);
        let close = '/';
        if (open === '/') {
            // The middle `/` ends the pattern and begins the replacement.
            take();
        } else {
            take();
            while (isBlank(at())) take();
            if (at() === '#') refuse(`a '#' between the two parts of an s///: perl takes it for the replacement's delimiter when it is hard against the pattern, and for a comment after a blank (T937); write the replacement in brackets`, pos());
            const second = at();
            if (BRACKETS[second] === undefined) refuse(`an s/// whose pattern is in brackets takes its replacement in brackets too: s{...}{...} (D227's rule)`, pos());
            close = BRACKETS[second]!;
            take();
        }
        const replacementPos = pos();
        const back: [number, number, number] = [i, line, col];
        const end = ends(close);
        while (i < end) take(true);
        take();
        const flagsPos = pos();
        const flags = run(isWord);
        const text = src.slice(from, i);
        const resume: [number, number, number] = [i, line, col];
        [i, line, col] = back;
        const delimiters = close === '/' ? '/' : BRACKETS_OPEN[close]! + close;
        if (flags.split('e').length > 2) refuse('/ee: perl works the replacement out, and then runs what it gives as code, a string eval, which is cut (D20, D353)', flagsPos);
        if (flags.includes('e')) {
            while (i < end) {
                if (at() === '\\' && delimiters.includes(src[i + 1] ?? '')) {
                    refuse(`a backslash before '${src[i + 1]}' in an /e replacement: perl takes it away before it reads the code, and keeps every other (T930, D353); write the code without it, or between other delimiters`, pos());
                }
                if (at() === '\\') take(true);
                if (i < end) take(true);
            }
            [i, line, col] = back;
            push({ kind: 'subst', text, body: written, bodyPos, flags, flagsPos, pos: start, code: true, replacement: { value: '' }, replacementPos });
            region = { end, resume, at: replacementPos };
            groups = true;
            return;
        }
        groups = true;
        replacing = true;
        const read = body(end, true, '', '', delimiters === '/' ? '' : delimiters);
        groups = false;
        replacing = false;
        [i, line, col] = resume;
        push({ kind: 'subst', text, body: written, bodyPos, flags, flagsPos, pos: start, code: false, replacement: read, replacementPos });
    };

    // A heredoc waiting for the end of its line, and where the lexer goes
    // on from when it gets there: past the body and its terminator.
    let heredoc: { line: number; resume: number; resumeLine: number; at: Pos } | undefined;

    // `<<"END"`, `<<END`, `<<'END'`, each with `~` or without (D123); the
    // `<<` is next. The body is read now, and skipped when the line ends.
    const hereDoc = (start: Pos): void => {
        const from = i;
        take();
        take();
        const squiggle = at() === '~';
        if (squiggle) take();
        const lead = `<<${squiggle ? '~' : ''}`;
        let quote = '';
        if (at() === '"' || at() === "'") quote = take();
        if (!isWordStart(at())) {
            refuse(isBlank(at()) || at() === ''
                ? `a blank after '${lead}${quote}': a heredoc's terminator is a word hard against it, ${lead}"END"`
                : `a heredoc's terminator is a word, a letter or '_' first: ${lead}"END"`, start);
        }
        const word = run(isWord);
        if (quote !== '') {
            if (at() !== quote) refuse(`a heredoc's terminator is a word between its quotes: ${lead}${quote}END${quote}`, start);
            take();
        }
        if (heredoc !== undefined) refuse('a second heredoc on one line: write each on a line of its own', start);
        const newline = src.indexOf('\n', i);
        const never = (): never => refuse(`a heredoc that never ends: no line is ${word} alone${squiggle ? ', after blanks' : ''}`, start);
        if (newline < 0) never();
        // The terminator's line: the word alone, or with `~` after blanks.
        let k = newline + 1;
        let indent = '';
        let bodyEnd = -1;
        let lineEnd = 0;
        while (k < src.length) {
            const e = src.indexOf('\n', k);
            lineEnd = e < 0 ? src.length : e;
            const text = src.slice(k, lineEnd);
            const blanks = squiggle ? text.length - text.replace(/^[ \t]*/, '').length : 0;
            if (text.slice(blanks) === word) {
                indent = text.slice(0, blanks);
                bodyEnd = k;
                break;
            }
            k = lineEnd + 1;
        }
        if (bodyEnd < 0) never();
        const text = src.slice(from, i);
        const [atI, atLine, atCol] = [i, line, col];
        i = newline + 1;
        line = atLine + 1;
        col = 1;
        const read = body(bodyEnd, quote !== "'", '', indent);
        const resumeLine = line + 1;
        [i, line, col] = [atI, atLine, atCol];
        heredoc = { line, resume: Math.min(lineEnd + 1, src.length), resumeLine, at: start };
        push(read.pieces === undefined
            ? { kind: 'str', text, value: read.value, pos: start }
            : { kind: 'str', text, value: '', pos: start, pieces: read.pieces });
    };

    while (i < src.length) {
        // The end of an /e replacement's code (step 20c): its closing
        // delimiter. What went on past it hid the delimiter from the code
        // perl reads, which ends there (T936).
        if (region !== undefined && i >= region.end) {
            if (i > region.end) refuse('what stands in this /e replacement runs on past its closing delimiter: perl finds where the replacement ends first, counting brackets in the raw text, and then reads the code between (T936, D353)', region.at);
            push({ kind: 'substEnd', text: '', pos: pos() });
            [i, line, col] = region.resume;
            region = undefined;
            groups = false;
            continue;
        }
        const c = at();
        const start = pos();
        // A heredoc's line ends here, and the lexer goes on past its body
        // (D123); what went on past the end of the line hid the body from
        // perl, or moved it (T264).
        if (heredoc !== undefined && line !== heredoc.line) {
            refuse('this goes on past the end of the line a heredoc stands on: perl reads the body after it, or does not find it (T264)', heredoc.at);
        }
        if (heredoc !== undefined && c === '\n') {
            [i, line, col] = [heredoc.resume, heredoc.resumeLine, 1];
            heredoc = undefined;
            continue;
        }
        // POD (step 16d, D255): a line that begins `=` and a letter (not `_`:
        // perl does not compile `=_x`, T673), where a
        // statement may begin, to a line that begins `=cut` and no more of a
        // word, or the end of the file; a comment to the language. perl
        // takes such a line for a syntax error anywhere else, and `=cut`
        // alone begins POD too (T666). A `# line N` comment in it still
        // moves the line a die names, to perl (T667).
        if (c === '=' && start.col === 1 && /^[A-Za-z]$/.test(src[i + 1] ?? '')) {
            if (!statementMayBegin()) refuse('a line that begins = and a word in the middle of a statement: perl takes it for POD only where a statement may begin, and does not compile it here', start);
            let first = true;
            while (i < src.length) {
                const end = src.indexOf('\n', i) < 0 ? src.length : src.indexOf('\n', i);
                const text = src.slice(i, end);
                if (/^#[ \t]*line[ \t]+[0-9]/.test(text)) refuse("a line '# line' and a number in POD: perl takes it for a line directive even there, which changes the line and the file a die names: reword it", pos());
                const cut = !first && /^=cut(?![A-Za-z0-9_])/.test(text);
                first = false;
                while (i < end) take(true);
                if (i < src.length) take(true);
                if (cut) break;
            }
            continue;
        }
        if (isBlank(c)) {
            take();
        } else if (c === '#') {
            // perl reads switches from a line that starts `#!`, after any
            // blanks, if it is line 1: `-n` wraps the program in a loop
            // over stdin, and a line that doesn't say `perl` names another
            // program to run in perl's place. And line 1 is whichever line
            // perl calls 1: a `# line 1` comment above it will do. So no
            // line may start that way (T72, D33).
            if (src[i + 1] === '!' && lastLine !== line) {
                refuse("a line that starts '#!' is not in the language: perl can take switches from it", start);
            }
            // perl takes the line and the file a `die` names from a comment
            // that begins its line `# line N`, with any blanks (T74, T311,
            // D147). Refused wherever perl might read one, and a little
            // more.
            if (start.col === 1 && /^#[ \t]*line[ \t]+[0-9]/.test(src.slice(i, src.indexOf('\n', i) < 0 ? src.length : src.indexOf('\n', i)))) {
                refuse("a comment that begins its line '# line' and a number is a line directive, to perl, which changes the line and the file a die names: reword it", start);
            }
            // (In an /e replacement a comment ends where its code does.)
            run(ch => ch !== '\n' && (region === undefined || i < region.end), true);
        } else if (c === '-' && isFileTest(src.slice(i, i + 2)) && !isWord(src[i + 2] ?? '') && !src.startsWith('=>', past(i + 2, true))) {
            // A file test (step 21c, D400): a minus hard against its
            // letter, and no more of a word after it, wherever it stands
            // (T135). One word, so that `-s` and `-x` are not `s///` and
            // the operator `x`. Before `=>` it is a string, to perl.
            take();
            push({ kind: 'word', text: `-${take()}`, pos: start });
        } else if (c === '"' || c === "'") {
            push(string(start));
        } else if (c === '/' && !afterValue() && !bareUnary(tokens.at(-1)) && !afterAttribute()) {
            // Where a value may begin, a slash begins a pattern (T90). (Not
            // after `rand` or `srand`, where the parser refuses whatever
            // operator follows, D207; nor after a field's attribute, before
            // `//=`: the merge of 19 with 17a and 22.)
            pattern(start, false);
        } else if (['s', 'tr', 'y'].includes(src.slice(i, wordEnd(i))) && !afterValue() && !nameNext() && !src.startsWith('=>', past(wordEnd(i), true))
            && !(tokens.at(-1)?.kind === 'word' && NAMES.get(tokens.at(-1)!.text)?.kind === 'sub')
            && (src[wordEnd(i)] === '/' || BRACKETS[src[wordEnd(i)] ?? ''] !== undefined || '!#%&*+,-.:;=?^|~"\''.includes(src[wordEnd(i)] ?? 'a'))) {
            // Step 20's: perl reads a substitution or a transliteration here.
            if (src.slice(i, wordEnd(i)) === 's') {
                // One in an /e replacement's code would change `$1` for the
                // rest of it (T899).
                if (region !== undefined) refuse('an s/// in an /e replacement: perl sets $1 and its kin from it for the rest of the replacement (T899, D353); work it out before, into a my', start);
                substitution(start);
            } else transliteration(start);
        } else if (c === 'm' && !afterValue() && !nameNext() && wordEnd(i) === i + 1 && !(tokens.at(-1)?.kind === 'word' && NAMES.get(tokens.at(-1)!.text)?.kind === 'sub')
            && !src.startsWith('=>', past(i + 1, true))
            && (src[i + 1] === '/' || BRACKETS[src[i + 1] ?? ''] !== undefined || '!#%&*+,-.:;=?^|~"\''.includes(src[i + 1] ?? 'a'))) {
            if (src[i + 1] !== '/' && BRACKETS[src[i + 1]!] === undefined) {
                refuse(`m${src[i + 1]}...: a pattern's delimiters are '/' and, after m, a bracket hard against it (D227, T541): m{...}`, start);
            }
            pattern(start, true);
        } else if (c === 'm' && !afterValue() && !nameNext() && wordEnd(i) === i + 1 && !(tokens.at(-1)?.kind === 'word' && NAMES.get(tokens.at(-1)!.text)?.kind === 'sub')
            && ' \t\n'.includes(src[i + 1] ?? 'a') && '/{([<'.includes(src[past(i + 1, true)] ?? 'a')) {
            // perl skips the blanks and takes what comes for the pattern's
            // delimiter (T571).
            refuse("a blank between m and its pattern: perl takes it; write the delimiter hard against the m, m{...}, or /.../ (D227)", start);
        } else if ((src.slice(i, wordEnd(i)) === 'tr' || src.slice(i, wordEnd(i)) === 'y' || src.slice(i, wordEnd(i)) === 's') && !afterValue() && !nameNext()
            && !(tokens.at(-1)?.kind === 'word' && NAMES.get(tokens.at(-1)!.text)?.kind === 'sub')
            && ' \t\n'.includes(src[wordEnd(i)] ?? 'a') && '/{([<'.includes(src[past(wordEnd(i), true)] ?? 'a') && !src.startsWith('=>', past(wordEnd(i), true))) {
            // perl skips the blanks and takes what comes for the delimiter,
            // as it does after `m` (T571).
            refuse(`a blank between ${src.slice(i, wordEnd(i))} and its ${src.slice(i, wordEnd(i)) === 's' ? 'parts' : 'lists'}: perl takes it; write the delimiter hard against the ${src.slice(i, wordEnd(i))}, ${src.slice(i, wordEnd(i))}/.../.../`, start);
        } else if (isDigit(c) || (c === '.' && isDigit(src[i + 1] ?? '') && !afterValue())) {
            push(number(start));
        } else if (isWordStart(c) && !afterValue() && !nameNext() && src.startsWith('=>', past(wordEnd(i), true))) {
            // A word before `=>` is a string, whatever the word (T214):
            // on one line. Across the end of a line perl makes a string
            // of every word but a `v` and digits, which is a version
            // string there, the character of that number (T224).
            if (!src.startsWith('=>', past(wordEnd(i), false))) {
                refuse(`${src.slice(i, wordEnd(i))} and its '=>' are on one line: across the end of a line perl does not make a string of every word; write the word in quotes`, start);
            }
            bare();
        } else if (c === '=' && src[i + 1] === '>') {
            // The fat comma: a comma, the word before it a string already.
            take(); take();
            push({ kind: ',', text: '=>', pos: start });
        } else if (c === '%' && (!afterValue() || (tokens.at(-1)?.kind === 'word' && tokens.at(-1)!.text === 'undef' && (isWordStart(src[i + 1] ?? '') || src[i + 1] === '{' || src[i + 1] === '$')))) {
            // A hash, `%name` (step 12). After a value the same character
            // is the modulus, as it is to perl; but after `undef` perl
            // takes a hash for undef's argument (step 16d, D252).
            take();
            // In a signature a `%` alone is a parameter with no name.
            if (signature > 0 && !isWordStart(at()) && at() !== '$' && at() !== '{') {
                push({ kind: 'hash', text: '%', name: '', pos: start });
                continue;
            }
            if (at() === '$') {
                bareDeref('%', start);
                continue;
            }
            if (at() === '{') {
                cast('%', start);
                continue;
            }
            if (!isWordStart(at())) refuse("after '%' comes a name: a letter or '_', then letters, digits and '_'", start);
            const name = run(isWord);
            if (name === '_') refuse("%_ is perl's own, and not in the language", start);
            if (name.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, start);
            if (at() === '{') refuse(`%${name}{...} is a slice of keys and values, and not in the language`, start);
            if (at() === '[') refuse(`%${name}[...] is a slice of indexes and values, and not in the language`, start);
            push({ kind: 'hash', text: '%' + name, name, pos: start });
        } else if (isWordStart(c) && !afterValue() && !nameNext() && ['q', 'qq', 'qw'].includes(src.slice(i, wordEnd(i)))
            && !(tokens.at(-1)?.kind === 'word' && NAMES.get(tokens.at(-1)!.text)?.kind === 'sub')) {
            // (`sub q(...)` names a sub, which the parser refuses: T28.)
            quoteLike(start);
        } else if (c === '<' && src.startsWith('<<>>', i) && !afterValue()) {
            refuse("<<>> reads the files named in @ARGV, or stdin, and is not in the language (D211): read stdin with <STDIN>", start);
        } else if (c === '<' && src[i + 1] === '<' && !afterValue()) {
            if (region !== undefined) refuse('a heredoc in an /e replacement: perl reads its body from the lines after the replacement; work it out before, into a my', start);
            hereDoc(start);
        } else if (c === '<' && !afterValue() && !bareUnary(tokens.at(-1))) {
            // Where a value may begin, `<` begins a readline or a glob to
            // perl (step 21a, D211): `<STDIN>` alone is in. (After `rand`
            // or `srand` the parser refuses whatever operator follows,
            // D207: the merge of 21 with 22.)
            if (src.startsWith('<STDIN>', i)) {
                for (let k = 0; k < '<STDIN>'.length; k++) take();
                push({ kind: 'readline', text: '<STDIN>', pos: start });
                continue;
            }
            const close = src.indexOf('>', i);
            const inside = close < 0 ? '' : src.slice(i + 1, close);
            if (inside === '') refuse("<> reads the files named in @ARGV, or stdin, and is not in the language (D211): read stdin with <STDIN>", start);
            // `<$fh>` (step 21b, D281): one scalar variable. Anything
            // more in the angle brackets is a glob to perl (T693).
            if (/^\$[A-Za-z_][A-Za-z0-9_]*$/.test(inside)) {
                for (let k = 0; k < inside.length + 2; k++) take();
                if (inside.length - 1 > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, start);
                push({ kind: 'readline', text: `<${inside}>`, name: inside.slice(1), pos: start });
                continue;
            }
            if (inside.startsWith('$')) refuse(`<${inside}>: a line is read from a file handle in a scalar variable, <$fh>; anything more in the angle brackets is a glob to perl (D281, T693): take the handle into a my first`, start);
            if (/^[A-Za-z_][A-Za-z0-9_]*$/.test(inside)) refuse(`<${inside}>: a bareword file handle, which is not in the language (D211); stdin is read with <STDIN>`, start);
            refuse("'<' where a value begins is a readline or a glob to perl: the readlines of the language are <STDIN> and <$fh>, a scalar variable hard against both angle brackets (D211, D281)", start);
        } else if (isWordStart(c)) {
            const operator = afterValue();
            const name = nameNext();
            let text = run(isWord);
            // `A::B`, a class's name, `main::f`, a sub of the program's
            // called by its whole name, and `SUPER::m` (step 17a): one word.
            while (src.startsWith('::', i) && isWordStart(src[i + 2] ?? '')) {
                take();
                take();
                text += '::' + run(isWord);
            }
            // `__END__` and `__DATA__` (step 16d, D255) end the program,
            // where a statement may begin; what follows is never read.
            // (`<DATA>` is not in the language: D20.)
            if (text === '__END__' || text === '__DATA__') {
                if (!statementMayBegin()) refuse(`${text} in the middle of a statement: perl ends the program there, and does not compile what came before it`, start);
                break;
            }
            if (text.includes('::') || name) {
                if (text.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, start);
                push({ kind: 'word', text, pos: start });
                continue;
            }
            // After a value, `x` is the repetition operator. perl takes
            // it hard against a number too, `"ab" x3`, and stops at `$s
            // x3`, where `x3` is a word to it (T57): here it is a word of
            // its own. `x=` is the assignment.
            // The other operators that are words (`lt`, `and`) are
            // operators after a value too, and `not` is one before one.
            // Each is a word of its own: `1 lt2` is no operator to perl.
            if (operator ? infixOp(text) : prefixOp(text)) {
                // `x=` is one operator to perl, the assignment.
                if (operator && at() === '=' && infixOp(text + '=')) text += take();
                push({ kind: 'op', text, pos: start });
                continue;
            }
            if (operator && text[0] === 'x' && [...text.slice(1)].every(isDigit)) {
                refuse(`${text}: the repetition operator is a word of its own: write x ${text.slice(1)}`, start);
            }
            // A `v` and digits is a version literal, and takes the groups
            // of `.digits` that follow.
            const isVersion = text.length > 1 && text[0] === 'v' && [...text.slice(1)].every(isDigit);
            while (isVersion && at() === '.' && isDigit(src[i + 1] ?? '')) text += take() + run(isDigit);
            // perl looks at the one character after it to decide that this
            // is a version, and a `#` there isn't good enough: `use
            // v5.42#c` asks for a module called v5 (T75).
            // (`take` first, so that a character no program may hold is
            // refused as that.)
            if (isVersion && i < src.length && !isBlank(at()) && at() !== ';') {
                refuse(`${text} runs into '${take()}': perl reads a version only before a blank or ';'`, start);
            }
            // `say (` with exactly one space: perl looks along the rest
            // of the line, as text, for the bracket that closes this one
            // and then for what may follow a call, and warns `say (...)
            // interpreted as function` when it doesn't find them (T76).
            // It counts every bracket it passes, one in a string or a
            // comment too, so `say ("(");` warns (T100). The characters
            // it is content to find are its own list, begun with `;`.
            // The parser refuses it, after what it has to say itself.
            let asFunction = false;
            if (NAMES.get(text)?.kind === 'statement' && at() === ' ' && src[i + 1] === '(') {
                const newline = src.indexOf('\n', i);
                const end = newline < 0 ? src.length : newline;
                let w = i + 2;
                let level = 1;
                for (; w < end && level > 0; w++) level += src[w] === '(' ? 1 : src[w] === ')' ? -1 : 0;
                while (w < end && (src[w] === ' ' || src[w] === '\t')) w++;
                asFunction = level > 0 || w >= end || !';&/|})]oaiuwef!='.includes(src[w]!);
            }
            push(isVersion ? { kind: 'version', text, pos: start } : asFunction ? { kind: 'word', text, pos: start, asFunction } : { kind: 'word', text, pos: start });
        } else if (c === '$') {
            // A variable is `$name`, and nothing else (D55): perl also
            // takes `$ name` and `${name}`, and warns of the second.
            const dollar = i;
            take();
            if (signature > 0 && !isWordStart(at())) {
                push({ kind: 'var', text: '$', name: '', pos: start });
                continue;
            }
            // `$#name`, the last index of `@name`. perl takes `$#{name}`
            // and warns, and `$# name` not at all.
            if (at() === '#') {
                take();
                if (at() === '$') {
                    bareDeref('$#', start);
                    continue;
                }
                if (at() === '{') {
                    cast('$#', start);
                    continue;
                }
                if (!isWordStart(at())) refuse("after '$#' comes an array's name: $#a is the last index of @a", start);
                const array = run(isWord);
                if (array.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, start);
                push({ kind: 'lastindex', text: '$#' + array, name: array, pos: start });
                continue;
            }
            if (at() === '$' && (isWordStart(src[i + 1] ?? '') || src[i + 1] === '{' || src[i + 1] === '$')) {
                bareDeref('$', start);
                continue;
            }
            if (at() === '{') {
                if (src[i + 1] === '!' && src[i + 2] === '}') refuse("${!}: perl's $! is written $! (D273)", start);
                cast('$', start);
                continue;
            }
            // `$!` (step 21b; D273): the system's words for why the last
            // open failed. `$!{...}` and `$![...]` are elements of perl's
            // own %! and @!.
            if (at() === '!') {
                take();
                if (at() === '{' || at() === '[') refuse(`$!${at()} is an element of perl's own ${at() === '{' ? '%!' : '@!'}, which is not in the language (D273)`, start);
                push({ kind: 'word', text: '$!', pos: start });
                continue;
            }
            // In an /e replacement's code, `$1` to `$9`, `${1}` to `${9}`
            // and `$&` are the match's (step 20c, D352).
            if (groups && (isDigit(at()) || at() === '&' || at() === '`' || at() === "'" || at() === '+' || (at() === '{' && isDigit(src[i + 1] ?? '')))) {
                const n = group(start);
                if (n !== undefined) {
                    if (src.startsWith('::', i)) refuse(`'::' hard after ${src.slice(dollar, i)} in an /e replacement: perl reads a variable of another package`, pos());
                    push({ kind: 'group', text: src.slice(dollar, i), n, pos: start });
                    continue;
                }
            }
            if (at() === '{') {
                if (src[i + 1] === '!' && src[i + 2] === '}') refuse("${!}: perl's $! is written $! (D273)", start);
                cast('$', start);
                continue;
            }
            // A match's captures by perl's variables (step 19): not in.
            if ((isDigit(at()) && at() !== '0') || at() === '&' || at() === '`' || at() === "'") {
                refuse(`$${at()}, a variable a match sets, is not in the language: a match where a list is wanted gives what it captured, my ($x) = $s =~ /(...)/; (D228, T554)`, start);
            }
            if (!isWordStart(at())) refuse("after '$' comes a name: a letter or '_', then letters, digits and '_'", start);
            const name = run(isWord);
            // `$a[0]` is an element of `@a`, which is a name an array may
            // have; `$a` alone is `sort`'s (D55).
            // `$_` is what a `for`, a `map` or a `grep` gives its block
            // (step 10b); `$_[0]` is an element of `@_`, to perl.
            if (name === '_' && (at() === '[' || at() === '{')) refuse(`$_${at()} is an element of perl's own @_ or %_, which are not in the language`, start);
            // (`$a` and `$b` are a `sort` block's, step 10c: the resolver
            // refuses them anywhere else.)
            // perl stops the compile at a longer one: `Identifier too long`.
            if (name.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, start);
            // perl takes a variable that comes first after `say` or
            // `print`, brackets between or not, for a file handle when
            // what follows the blank after it could begin a value, and
            // dies or doesn't compile (T26, T111). The same after
            // `substr(` and `index(`, which are list operators to perl
            // too: `substr($x -1, 0)` doesn't compile (T125). The list is perl's own
            // (toke.c), less what is no program here either way: a sign
            // hard against what follows it, a dot and a digit, a star, a
            // percent, a less-than or an ampersand hard against a name, a
            // slash hard against anything but an equals or a slash.
            let before = tokens.length - 1;
            while (tokens[before]?.kind === '(') before -= 1;
            const lop = tokens[before];
            const lopKind = lop?.kind === 'word' ? NAMES.get(lop.text)?.kind : undefined;
            // (And after `die`, `warn`, `join`, `reverse` and `sprintf`, which
            // are list operators as much: `warn $x -1;` does not compile,
            // `Missing comma after first argument to warn function`. Found
            // by step 21b's review, T696.)
            if (lop !== undefined && (lopKind === 'statement' || lopKind === 'function' || lopKind === 'listop') && isBlank(at())) {
                let w = i;
                while (w < src.length && (isBlank(src[w]!) || src[w] === '#')) {
                    w = src[w] === '#' ? Math.max(src.indexOf('\n', w), w + 1) : w + 1;
                }
                const a = src[w] ?? '';
                const b = src[w + 1] ?? '';
                const c = src[w + 2] ?? '';
                const hard = b !== '' && !isBlank(b);
                // (Step 22b, T478: `~` begins a value whatever follows it,
                // and `<<` hard against anything but a blank or `=` is a
                // heredoc to perl.)
                const handle = ((a === '-' || a === '+') && hard && b !== '=')
                    || a === '~'
                    // (Right after `say`, `print` or `printf`, a heredoc is
                    // what is written to the handle, below: the merge of 21
                    // with 22.)
                    || (a === '<' && b === '<' && c !== '' && !isBlank(c) && c !== '=' && !(lopKind === 'statement' && before === tokens.length - 1 && (c === '"' || c === "'" || c === '~' || isWordStart(c))))
                    || (a === '.' && isDigit(b))
                    || ((a === '*' || a === '%' || a === '<' || a === '&') && isWordStart(b))
                    || (a === '/' && hard && b !== '=' && b !== '/');
                if (handle) {
                    const sign = a === '<' && b === '<' ? '<<' : a;
                    refuse(`${lop.text} $${name} ${sign}${sign === '<<' ? c : b}: perl takes $${name} for a file handle here; put a blank after the '${sign}', or none before it`, start);
                }
                // And where what follows the blank can only begin a value,
                // the variable is the handle written to (step 21b; D278,
                // T684): a quote, a digit, `$` or `@`, `!` that is no
                // `!=` or `!~`, a heredoc, a bracket (which the parser
                // refuses), a word that is no operator. Right after `say`,
                // `print` or `printf`, no bracket between.
                const word = isWordStart(a) ? src.slice(w, wordEnd(w)) : '';
                const begins = a === '"' || a === "'" || isDigit(a) || a === '$' || a === '@' || (word !== '' && !HANDLE_NOT.has(word));
                if (lopKind === 'statement' && before === tokens.length - 2 && begins) {
                    refuse(`${lop.text}($${name} ...): perl takes $${name} for a file handle here; a handle stands before the list with no bracket, ${lop.text} $${name} ...; (D278)`, start);
                }
                if (lopKind === 'statement' && before === tokens.length - 1) {
                    if (a === '\\') refuse(`${lop.text} $${name} \\...: perl takes $${name} for a file handle here, and warns (T684); write ${lop.text} {$${name}} \\...`, start);
                    const written = a === '"' || a === "'" || isDigit(a) || a === '$' || a === '@' || a === '(' || (a === '!' && b !== '=' && b !== '~')
                        || (a === '<' && b === '<' && !isBlank(src[w + 2] ?? ' ') && src[w + 2] !== '=')
                        || (word !== '' && !HANDLE_NOT.has(word));
                    if (written) {
                        push({ kind: 'var', text: '$' + name, name, pos: start, handle: true });
                        continue;
                    }
                }
            }
            push({ kind: 'var', text: '$' + name, name, pos: start });
        } else if (c === '@') {
            // An array, `@name`: perl takes `@ name` and `@{name}` too.
            take();
            if (signature > 0 && !isWordStart(at())) {
                push({ kind: 'array', text: '@', name: '', pos: start });
                continue;
            }
            if (at() === '$') {
                bareDeref('@', start);
                continue;
            }
            if (at() === '{') {
                cast('@', start);
                continue;
            }
            if (!isWordStart(at())) refuse("after '@' comes a name: a letter or '_', then letters, digits and '_'", start);
            const name = run(isWord);
            if (name === '_') refuse('@_ is not in the language: a sub has a signature (D17)', start);
            if (name.length > NAME_MAX_LENGTH) refuse(`a name of more than ${NAME_MAX_LENGTH} characters: perl refuses it as too long`, start);
            push({ kind: 'array', text: '@' + name, name, pos: start });
        } else if (c === ';' || c === '(' || c === ')' || c === ',' || c === '?' || c === ':' || c === '{' || c === '}' || c === '[' || c === ']') {
            // `sub NAME (` opens a signature, and its own `)` closes it.
            const [word, name] = [tokens.at(-2), tokens.at(-1)];
            // And `sub (` of a sub with no name (step 14).
            const anon = c === '(' && signature === 0 && name?.kind === 'word' && NAMES.get(name.text)?.kind === 'sub';
            if (anon) anonSignature = true;
            // (And `method NAME (`, step 17a.)
            if (c === '(' && (signature > 0 || anon || (word?.kind === 'word' && (NAMES.get(word.text)?.kind === 'sub' || NAMES.get(word.text)?.kind === 'method') && name?.kind === 'word'))) signature += 1;
            if (c === ')' && signature > 0) {
                signature -= 1;
                if (signature === 0 && anonSignature) anonClosed = tokens.length;
                if (signature === 0) anonSignature = false;
            }
            // A brace hard after a variable opens a hash's key, `$h{...}`.
            // (perl takes a blank between the two, and the parser refuses
            // it: nothing else a brace could be stands after a variable.)
            // So does one hard after another subscript, or after an arrow
            // (step 13a): `$h{a}{b}`, `$a[0]{k}`, `$r->{k}`.
            const keyed = name?.kind === 'var' || name?.kind === 'array' || name?.kind === ']' || (name?.kind === '}' && name.subscript === true)
                || (name?.kind === 'op' && (name.text === '->' || name.text === '->@'));
            if (c === '{' && keyed && lastEnd === i) {
                braces.push('subscript');
                push({ kind: '{', text: take(), pos: start, subscript: true });
                // One word alone in the braces is that string, whatever
                // the word (T215): on one line with its braces. Across the
                // end of a line `true` is the key 1 to perl, and `v65` is
                // `A`, in silence (T223).
                // And `-word` alone there is the string `-word`.
                const sign = past(i, false);
                if (src[sign] === '-' && isWordStart(src[sign + 1] ?? '') && src[past(wordEnd(sign + 1), false)] === '}') {
                    const text = src.slice(sign, wordEnd(sign + 1));
                    refuse(`${text} alone in a hash's braces is the string ${text}, to perl: write it in quotes`, { ...pos(), col: col + sign - i });
                }
                const from = past(i, true);
                if (isWordStart(src[from] ?? '') && src[past(wordEnd(from), true)] === '}') {
                    const near = past(i, false);
                    if (near !== from || src[past(wordEnd(near), false)] !== '}') {
                        refuse(`a word alone in a hash's braces is on one line with them: across the end of a line perl does not make a string of every word; write the word in quotes`, start);
                    }
                    run(ch => ch === ' ' || ch === '\t');
                    bare();
                }
                continue;
            }
            // `print { EXPR } LIST` (step 21b; D278): what gives the file
            // handle, right after the word. Its closing brace ends no
            // value: the list follows.
            if (c === '{' && name?.kind === 'word' && NAMES.get(name.text)?.kind === 'statement') {
                braces.push('handle');
                push({ kind: '{', text: take(), pos: start, handle: true });
                continue;
            }
            if (c === '{' && opensHash()) {
                braces.push('anon');
                push({ kind: '{', text: take(), pos: start, anon: true });
                continue;
            }
            // The block of a sub with no name (step 14): after the word, or
            // after its signature.
            if (c === '{' && ((name?.kind === 'word' && NAMES.get(name.text)?.kind === 'sub') || (name?.kind === ')' && anonClosed === tokens.length - 1))) {
                braces.push('sub');
                push({ kind: '{', text: take(), pos: start, sub: true });
                continue;
            }
            if (c === '{') {
                braces.push('block');
                const opener = name?.kind === '(' ? tokens.at(-2) : name;
                const word = opener?.kind === 'word' ? NAMES.get(opener.text)?.kind : undefined;
                inline.push(word === 'binder' || word === 'sort' || (opener?.kind === 'word' && opener.text === 'do'));
            }
            if (c === '}') {
                const opened = braces.pop();
                if (opened === 'block' && inline.pop() === true) {
                    push({ kind: '}', text: take(), pos: start, inline: true });
                    continue;
                }
                if (opened === 'sub') {
                    push({ kind: '}', text: take(), pos: start, sub: true });
                    continue;
                }
                if (opened === 'handle') {
                    push({ kind: '}', text: take(), pos: start, handle: true });
                    continue;
                }
                if (opened === 'subscript' || opened === 'anon') {
                    push(opened === 'subscript' ? { kind: '}', text: take(), pos: start, subscript: true } : { kind: '}', text: take(), pos: start, anon: true });
                    continue;
                }
                if (opened === 'deref' || opened === 'sderef') {
                    push({ kind: '}', text: take(), pos: start, deref: true });
                    // perl reads a subscript after the braces, the blank
                    // between too (`@{$r} [0]` is a slice), and an arrow
                    // after them dies (T246): the arrow says it (D108).
                    const after = past(i, true);
                    if (src[after] === '[' || src[after] === '{') refuse(`a subscript after the braces of a dereference is cut (D108): write $r->[...], $r->{...}, or the slice $r->@[...], $r->@{...}`, start);
                    // After `${ ... }` perl takes an arrow, through the
                    // reference the scalar holds: not at step 13c, where
                    // nothing follows a scalar through a reference.
                    if (src.startsWith('->', after) && opened === 'sderef') refuse("an arrow after ${ ... }: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first, my $s = ${ $r }; $s->[0]", start);
                    if (src.startsWith('->', after)) refuse("an arrow after the braces of a dereference: to perl it is an array used as a reference, which dies (D108); write the arrow after the reference itself", start);
                    continue;
                }
            }
            push({ kind: c, text: take(), pos: start });
            // `use utf8;` is in force from the next line (T73). Whether it
            // may stand where it does is the checker's to say.
            const [use, utf8] = [tokens.at(-3), tokens.at(-2)];
            if (c === ';' && use?.kind === 'word' && use.text === 'use' && utf8?.kind === 'word' && utf8.text === 'utf8') {
                utf8From = Math.min(utf8From, line + 1);
            }
        } else {
            // The longest of perl's operators that starts here: `--` is a
            // decrement and never two minus signs, `**` never two stars
            // (T27). One the language doesn't have yet is refused as the
            // whole operator it is to perl.
            const op = [3, 2, 1].map(n => src.slice(i, i + n)).find(s => OPERATORS.has(s)) ?? c;
            const last = tokens.at(-1);
            const between = src.slice(lastEnd, i);
            for (const _ of op) take();
            // The arrow (step 13a): an element through a reference, its
            // bracket hard against it. What else perl puts after one is
            // another sub-step's, or cut.
            if (op === '->') {
                const next = at();
                const two = src.slice(i, i + 2);
                // The whole container (step 13b): one token, and nothing
                // may be subscripted after it (perl does not compile
                // `$r->@*[0]`, and `$r->@*->[0]` dies).
                // The scalar through a reference (step 13c), the same: perl
                // does not compile `$r->$*[0]`, and takes `$r->$*->[0]`
                // through the reference the scalar holds, which waits.
                const whole = two === '@*' || two === '%*' || two === '$*' ? two : src.startsWith('$#*', i) ? '$#*' : undefined;
                if (whole !== undefined) {
                    for (const _ of whole) take();
                    push({ kind: 'op', text: op + whole, pos: start });
                    const after = past(i, true);
                    if (whole === '$*' && src.startsWith('->', after)) refuse("an arrow after ->$*: going on through a reference that a scalar through a reference holds is not in the language; take the scalar into a my first, my $s = $r->$*; $s->[0]", start);
                    if (src[after] === '[' || src[after] === '{' || src.startsWith('->', after)) refuse(`a subscript after ->${whole}: perl does not compile it, or dies; take the element through the reference itself, $r->[...]`, start);
                    continue;
                }
                // A slice through a reference (step 13b): `->@` and then its
                // bracket, a key's brace if it is one.
                if (two === '@[' || two === '@{') {
                    take();
                    push({ kind: 'op', text: '->@', pos: start });
                    continue;
                }
                if (two === '%[' || two === '%{') refuse(`->${two}...: a slice of keys and values is cut (D108)`, start);
                // A call through a reference (step 14): the parser reads its
                // brackets. `->&*` is cut (D21, D165).
                if (next === '(') {
                    push({ kind: 'op', text: op, pos: start });
                    continue;
                }
                if (src.startsWith('&*', i)) refuse("->&*: a call by '&' is cut (D21, D165): call through the reference with its brackets, $f->(...)", start);
                // A method call (step 17a): the name is the parser's. And
                // `->&NAME`, a call of a `my method` (T424).
                if (next === '&' && isWordStart(src[i + 1] ?? '')) {
                    take();
                    push({ kind: 'op', text: '->&', pos: start });
                    continue;
                }
                if (next === '&') refuse("'->&' and no name hard after it: a call of a my method is $self->&name(...)", start);
                if (next === '$') refuse("'->' and a variable: a method chosen by what a variable holds is not in the language yet", start);
                if (isWordStart(next)) {
                    push({ kind: 'op', text: op, pos: start });
                    continue;
                }
                if (next !== '[' && next !== '{') refuse("after '->' comes '[', '{', '(' or a method's name, hard against it: $r->[0], $r->{k}, $f->(...), $o->m", start);
                push({ kind: 'op', text: op, pos: start });
                continue;
            }
            // `\&name` (step 14): `&` after a backslash, which the parser
            // reads. Anywhere else before a value, `&` calls a sub as perl's
            // old code does, which is cut (D21, D165).
            if (op === '&' && last?.kind === 'op' && last.text === '\\' && between === '') {
                push({ kind: 'op', text: op, pos: start });
                continue;
            }
            if (op === '&' && !afterValue()) refuse("'&' before a sub's name or a reference: a call by '&' is cut (D21, D165); call a sub by its name with brackets, name(...), or through a reference, $f->(...)", start);
            // A backslash (step 13a): what it may take is the parser's.
            if (op === '\\') {
                push({ kind: 'op', text: op, pos: start });
                continue;
            }
            // `...` where a value or a statement may begin is the statement
            // that dies (D145), and the parser says where it may stand;
            // after a value it is perl's other range, and not in.
            const yada = NAMES.get(op)?.kind === 'yada' && !afterValue();
            // perl's string bitwise operators, cut (T46, D204).
            if (STRINGWISE.has(op)) refuse(`'${op}' is perl's string bitwise operator, which is cut (D204): the bit operators here are numeric`, start);
            if (!prefixOp(op) && !infixOp(op) && !stepOp(op) && !yada) refuse(`'${op}' is not in the language yet`, start);
            // `$x =- $y`: perl warns `Reversed -= operator` when a sign is
            // hard after a `=` and a blank follows the sign (T127).
            if (infixOp(op)?.assign && op.length === 1 && prefixOp(at())?.sign && isBlank(src[i + 1] ?? '')) {
                refuse(`'${op}${at()}' with a blank after it: perl warns that it reads as '${at()}${op}' reversed; put a blank after the '${op}'`, start);
            }
            // A sign after a named unary operator is the sign of its
            // argument, `length -5`, and perl warns that the rest are
            // ambiguous: `length - 5` and `length-5`, which read as a
            // subtraction and aren't one. It goes by the characters: a
            // blank before the sign and none after (T94). On a line
            // below the name perl looks at how that line begins; here
            // the sign is on the name's own line.
            // (`exit` takes its argument as one does, and perl warns of
            // `exit - 1` and `exit-1` in the same words: step 21a, T517.)
            if (prefixOp(op)?.sign && last?.kind === 'word' && (NAMES.get(last.text)?.kind === 'unary' || NAMES.get(last.text)?.kind === 'exit')
                && (between === '' || [...between].some(ch => ch !== ' ' && ch !== '\t') || isBlank(at()))) {
                refuse(`${last.text} ${op}: perl warns that this is ambiguous: write ${last.text}(${op}...)`, start);
            }
            push({ kind: 'op', text: op, pos: start });
        }
    }
    tokens.push({ kind: 'eof', text: '', pos: pos() });
    return tokens;
};
