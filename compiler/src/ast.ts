import type { Regex } from './regex.ts';
import type { TransTable } from './trans.ts';

// The syntax tree: the one data structure the passes share (D29). Plain
// objects with a `kind`, a position on every node, and nothing changed
// after the parser has made it. The vocabulary starts from Crayon's
// (docs/BACKGROUND.md), which had no positions and no record of brackets.

// Lines and columns count from 1, columns in code points.
// `file` (step 18a): which of the program's files, by its number in the
// loader's list; none for the main file, which is 0.
export type Pos = { line: number; col: number; file?: number };

// `text` is the literal as written, since `010` and `10` are different
// things to perl; `value` is what it is worth: `0x1F` and `1_000` too.
export type Int = { kind: 'int'; text: string; value: bigint; pos: Pos; bracketed?: true };

// A literal with a point or an exponent (D38). `value` is the double
// nearest to what it says, which is how perl reads one.
export type Num = { kind: 'num'; text: string; value: number; pos: Pos; bracketed?: true };

// A string literal (D24). `text` is the literal as written, quotes and
// all; `value` is the string, its characters as JavaScript holds them: a
// character past U+FFFF is two units there and one character here.
export type Str = { kind: 'str'; text: string; value: string; pos: Pos; bracketed?: true };

// A double-quoted string with a variable in it (step 11a; D91 to D95):
// `parts` are its pieces from left to right, the text between as `str`s
// and each variable as the node it is outside a string (`var`, `array`,
// `elem`, `slice`, `lastindex`). It is one value, a Str, made where it
// stands (T196): no pass looks inside it for what a row of dots reads or
// a list names.
export type Interp = { kind: 'interp'; text: string; parts: readonly Expr[]; pos: Pos; bracketed?: true };

// An operator before its operand, `-x`; `pos` is the operator's.
export type Unary = { kind: 'unary'; op: string; operand: Expr; pos: Pos; bracketed?: true };

// An operator between two, `x + y`; `pos` is the operator's.
export type Binary = { kind: 'binary'; op: string; left: Expr; right: Expr; pos: Pos; bracketed?: true };

// `bracketed` says the expression was written in brackets of its own,
// `(x + y)`. The tree's shape already holds the grouping; this is for the
// places where perl gives the brackets themselves a meaning (a list
// against a scalar on the left of `=`, later).
export type Expr = Int | Num | Str | Interp | Constant | Var | My | Assign | Step | Unary | Binary | Ternary | Apply | Invoke
    | ArrayVar | MyArray | Elem | LastIndex | List | Slice | ArrayOp | ListAssign | ListOp | Binder | Sort | HashOp
    | Chain | Anon | Ref | Deref | Sderef | AnonSub | CallRef | SubRef | CurSub
    | MethCall | ClassCall | New | CurClass | Isa | Readline | StdinEof | Match | Trans | Split | Subst | Group;

// Step 17a (D170 to D178, D187). A method call, `EXPR->NAME(ARGS)` or
// `EXPR->NAME`: the invocant is worked out first, then the arguments, and
// the invocant is read when the call is made, as an argument that is a
// variable is (T405, T429). With `super`, `$self->SUPER::NAME(...)`,
// resolved as the program compiles (T431); with `lexical`,
// `$self->&NAME(...)`, a call of the class's `my method` (T424). `pos` is
// the name's.
export type MethCall = { kind: 'methcall'; invocant: Expr; name: string; args: readonly Expr[]; super?: true; lexical?: true; pos: Pos; bracketed?: true };

// `NAME->new(PAIRS)` (D173), and with no `cls`, `__CLASS__->new(PAIRS)`,
// of the object's own class; with `via`, `$c->new(PAIRS)`, `$c` the first
// parameter of a class method (D323). `pos` is the class's name's.
export type New = { kind: 'new'; cls?: string; via?: Var; args: readonly Expr[]; pos: Pos; bracketed?: true };

// A class method's call (D323): `NAME->m(ARGS)`, and with no `cls`,
// `__CLASS__->m(ARGS)`. (`$c->m(ARGS)`, on a class method's first
// parameter, is a MethCall the resolver finds is one.) `pos` is the
// method's name's.
export type ClassCall = { kind: 'classcall'; cls?: string; name: string; args: readonly Expr[]; pos: Pos; bracketed?: true };

// `__CLASS__` as a value: the name of the object's own class.
export type CurClass = { kind: 'curclass'; pos: Pos; bracketed?: true };

// `EXPR isa NAME`, NAME a class of the program's (T52). `pos` is `isa`'s.
// With `does`, `EXPR does NAME`, NAME a role of the program's (step 17b,
// D333): the same row and the same rules, and `cls` the role's name.
export type Isa = { kind: 'isa'; left: Expr; cls: string; pos: Pos; bracketed?: true; does?: true };

// `<STDIN>` (step 21a; D211): the next line, or undef, where one value is
// wanted, and every line that is left where a list is, as an array is its
// count or its elements. `eof(STDIN)` (D214).
// With `handle`, `<$fh>`: of the file handle the scalar variable holds
// (step 21b; D281).
export type Readline = { kind: 'readline'; handle?: Var; pos: Pos; bracketed?: true };
export type StdinEof = { kind: 'stdineof'; pos: Pos; bracketed?: true };

// A pattern match (step 19; D225 to D237): `subject =~ /pattern/` and,
// with `negate`, `subject !~ /pattern/`. `regex` is the pattern compiled
// (compiler/src/regex.ts). Where one value is wanted it is a boolean;
// where a list is, what it captured (D235). It works its subject out once
// and makes copies: it names nothing for the walks. `pos` is the
// operator's.
export type Match = { kind: 'match'; subject: Expr; negate?: true; regex: Regex; pos: Pos; bracketed?: true };

// A transliteration (step 20a; D351, D358): `subject =~ tr/.../.../`, or
// of `$_` alone (D330). `table` is its two lists made a table
// (compiler/src/trans.ts), whose `mode` says what it is: a count reads its
// subject, any one value; a copy (`/r`) makes a new string of it; a change
// stores the new string in its subject, a place or a bracketed assignment
// of one (D354), and is worth the count (D355). `pos` is the tr's.
export type Trans = { kind: 'trans'; subject: Expr; table: TransTable; pos: Pos; bracketed?: true };

// `split` (step 20b; D356, D357, D359): its pattern compiled, or with `awk`
// awk's way, `\s+` after the blanks the string begins with; the string,
// `$_` when none is written (D330); the limit, when one is; and `unseen`,
// the limit perl gives a split that is all of a list assignment's right
// side, one more than its scalars (T891, T919), set by the parser. Where a
// list is wanted its fields and captures, where one value is how many.
export type Split = { kind: 'split'; regex: Regex; awk: boolean; subject: Expr; limit?: Expr; unseen?: number; pos: Pos; bracketed?: true };

// A substitution (step 20c; D352 to D355): `subject =~ s/.../.../`, or of
// `$_` alone (D330). The replacement is an expression worked out once a
// match, the string the text makes or under /e (`code`) the code; `$1` in
// it is a `group`. Without /r (`copy`) the subject is a place, as a
// transliteration's that changes (D354), which the new string is stored in
// once, at the end, when something was replaced (T900); it is worth the
// count, or false (T896). Under /r it is any one value, and the new string
// or, when nothing matched, that value as it is (T927). `pos` is the s's.
export type Subst = { kind: 'subst'; subject: Expr; regex: Regex; replacement: Expr; code: boolean; copy: boolean; pos: Pos; bracketed?: true };
// In a replacement (D352): what group `n` of the match being replaced
// captured, undef when it took no part; `n` 0 is `$&`, the whole of it.
export type Group = { kind: 'group'; n: number; pos: Pos; bracketed?: true };

// A sub with no name, where a value may begin (step 14; D161): `sub
// (PARAMETERS) { ... }` and `sub { ... }`. Its value is a reference to the
// sub, holding the variables it uses from outside it. `pos` is the word's.
export type AnonSub = { kind: 'anonsub'; sub: Sub; pos: Pos; bracketed?: true };

// A call through a reference (step 14; D163, D164, D166): `EXPR->(ARGS)`,
// and after a subscript or another such call with the arrow left out,
// `$h{add}(1, 2)`, `$f->(1)(2)`. Its arguments are worked out first and
// then `head`, the reference (T370). `pos` is the head's.
export type CallRef = { kind: 'callref'; head: Expr; args: readonly Expr[]; pos: Pos; bracketed?: true };

// `\&name`, a reference to one of the program's named subs (step 14), one
// value for the whole run. `pos` is the backslash's.
export type SubRef = { kind: 'subref'; name: string; pos: Pos; bracketed?: true };

// `__SUB__`, in a sub with no name: that sub's own reference (step 14).
export type CurSub = { kind: 'cursub'; pos: Pos; bracketed?: true };

// An element through a reference (step 13a; D107): `EXPR->[I]` and
// `EXPR->{K}`, and either one after a subscript with the arrow left out,
// `$a[0][1]`, `$h{a}{b}`, `$r->[0]{k}`. `head` gives the reference: a
// scalar variable, an element (of a named array or hash, or another
// chain), a call, brackets round one value, `[ ]` or `{ }`. With `hash`,
// `index` is a key. `pos` is the head's.
export type Chain = { kind: 'chain'; head: Expr; index: Expr; hash?: true; pos: Pos; bracketed?: true };

// The whole container through a reference (step 13b; D108): `EXPR->@*`
// and `@{ EXPR }`, an array; with `hash`, `EXPR->%*` and `%{ EXPR }`; with
// `last`, `EXPR->$#*` and `$#{ EXPR }`, the array's last index. It stands
// where `@a`, `%h` and `$#a` may; `head` gives the reference, as a
// chain's does. `pos` is the head's for the postfix forms, the sigil's
// for the braces.
// A builtin that names an array or a hash, and a slice, have one in
// `deref` when what they name is reached through a reference, and their
// `name` is then the empty string.
export type Deref = { kind: 'deref'; head: Expr; hash?: true; last?: true; pos: Pos; bracketed?: true };

// The scalar through a reference (step 13c; D108): `EXPR->$*` and `${ EXPR
// }`. It stands where a scalar variable may, read and stored to; `head`
// gives the reference, as a chain's does. Reading through undef is D107's
// fault, and a store makes the scalar where the head is undef (T248). `pos`
// is the head's for the postfix form, the sigil's for the braces.
export type Sderef = { kind: 'sderef'; head: Expr; pos: Pos; bracketed?: true };

// `[ LIST ]`, a new array holding copies of the list's values, and with
// `hash`, `{ LIST }`, a new hash made from it: a reference to the new
// container (step 13a). `pos` is the opening bracket's.
export type Anon = { kind: 'anon'; items: readonly Expr[]; hash?: true; pos: Pos; bracketed?: true };

// `\@a` and `\%h`: a reference to the variable's own container (step
// 13a; D110). `pos` is the backslash's. And `\$x`, a reference to a scalar
// variable (step 13c), whose `of` is a `var`: such a variable lives in a
// cell, which the reference points at.
export type Ref = { kind: 'ref'; of: ArrayVar | Var; pos: Pos; bracketed?: true };

// An array, `@name`, and `my @name`, which declares one (D80).
// With `hash`, a hash, `%name` and `my %name` (step 12): the same nodes,
// because every rule about what an expression names, what is a list and
// the order things are worked out in is an array's (T218).
export type ArrayVar = { kind: 'array'; name: string; hash?: true; pos: Pos; bracketed?: true };
// `type` (step 25b, D374): `my Int @a`, what each element may be.
export type MyArray = { kind: 'myarray'; name: string; hash?: true; pos: Pos; bracketed?: true; type?: TypeAnn };

// An element, `$name[index]`, of the array `@name`; and `$#name`.
// With `hash`, `$name{key}`, of the hash `%name`, `index` its key.
export type Elem = { kind: 'elem'; name: string; index: Expr; hash?: true; pos: Pos; bracketed?: true };

// A builtin that names a hash (step 12a): `keys %name` and `values
// %name`; `exists $name{key}` and `delete $name{key}`; and `count`,
// `scalar(%name)` and `scalar` of its keys or values. `pos` is the
// word's, `at` the hash's.
// `delete @name{keys}` has `keys`, and gives a list (step 12b).
// `exists EXPR->{K}` and `delete EXPR->{K}` have `chain`, the element
// through a reference, and no `name` (step 13a).
export type HashOp = { kind: 'hashop'; op: 'keys' | 'values' | 'exists' | 'delete' | 'count'; name: string; key?: Expr; keys?: readonly Expr[]; chain?: Chain; deref?: Deref; pos: Pos; at: Pos; bracketed?: true };
export type LastIndex = { kind: 'lastindex'; name: string; pos: Pos; bracketed?: true };

// A list in brackets: no items, or two and more, or one with a comma
// after it. (One item in brackets is that item, `bracketed`.) `my`: it
// followed the word, `my ($x, @rest)`, and declares what it names.
export type List = { kind: 'list'; items: readonly Expr[]; my?: true; pos: Pos; bracketed?: true };

// A slice: `@name[indexes]`, of an array, or `(items)[indexes]`, of a
// list. `pos` is the opening square bracket's.
// With `hash`, `@name{keys}`, of the hash `%name`, `indexes` its keys (step 12b).
// Through a reference, `EXPR->@[...]` and `EXPR->@{...}` (step 13b), it
// has `deref`, and `name` is the empty string.
export type Slice = { kind: 'slice'; name?: string; items?: readonly Expr[]; indexes: readonly Expr[]; hash?: true; deref?: Deref; pos: Pos; bracketed?: true };

// A builtin that names an array: `push @name, args`, `pop(@name)`,
// `splice(@name, args)`, `scalar(@name)`. `pos` is the word's, `at` the
// array's.
export type ArrayOp = { kind: 'arrayop'; op: string; name: string; args: readonly Expr[]; deref?: Deref; pos: Pos; at: Pos; bracketed?: true };

// `join(SEP, LIST)` and `reverse(LIST)`, with brackets or without (step
// 10a): the builtins that take a list and name no array.
export type ListOp = { kind: 'listop'; op: string; args: readonly Expr[]; pos: Pos; bracketed?: true };

// `map { ... } LIST` and `grep { ... } LIST` (step 10b): `body` is the
// block's statements, the last an expression, which is the block's value;
// `var` is `$_`, as a declaration, new for each value of the list.
export type Binder = { kind: 'binder'; op: string; var: My; body: readonly Stmt[]; items: readonly Expr[]; pos: Pos; bracketed?: true };

// `sort LIST` and `sort { ... } LIST` (step 10c). With a block: `a` and
// `b` are `$a` and `$b`, as declarations, new for each comparison, and
// `body` the block's statements, the last an expression, which says
// which of the two comes first.
export type Sort = { kind: 'sort'; a?: My; b?: My; body?: readonly Stmt[]; items: readonly Expr[]; pos: Pos; bracketed?: true };

// A list assignment, `(targets) = value` and `my (targets) = value`: a
// statement (D78). A target is a variable, an element, `undef`, or, last,
// an array.
export type ListAssign = { kind: 'listassign'; targets: readonly Expr[]; my?: true; value: Expr; pos: Pos; bracketed?: true };

// A variable, `$name`; and `my $name`, which declares one where it stands
// and is that variable (D56). Which declaration a `Var` means is the
// resolver's to say.
// `implicit` (D330): a `$_` the program left out, after the builtin it
// names, so that a refusal can say which.
export type Var = { kind: 'var'; name: string; pos: Pos; bracketed?: true; implicit?: string };
// `type` (step 25a, D365): `my Int $n`, the annotation as written.
export type My = { kind: 'my'; name: string; pos: Pos; bracketed?: true; type?: TypeAnn };

// A type as it is written (step 25a; D365, D366): a name, `Int` or a
// class's or a role's, and for `Maybe[T]` its `arg`. What a name means is
// types.ts's to say; the parser knows only where one may stand. `pos` is
// the name's.
export type TypeAnn = { name: string; arg?: TypeAnn; pos: Pos };

// `$x = E`, `$x += E`: `pos` is the operator's. Its value is the variable.
export type Assign = { kind: 'assign'; op: string; target: Var | My | Elem | Chain | ArrayVar | MyArray | Deref | Sderef; value: Expr; pos: Pos; bracketed?: true };

// `++$x`, `$x++`, `--$x`, `$x--`: `before` says the operator comes first.
export type Step = { kind: 'step'; op: string; before: boolean; target: Var | Elem | Chain | Sderef; pos: Pos; bracketed?: true };

// A word that is a value: `true`, `false`, `undef` (D47, D48).
export type Constant = { kind: 'constant'; name: string; pos: Pos; bracketed?: true };

// `test ? then : else`; `pos` is the question mark's.
export type Ternary = { kind: 'ternary'; test: Expr; then: Expr; else: Expr; pos: Pos; bracketed?: true };

// A builtin that has a value, applied to its arguments: `length "abc"`,
// `substr($s, 1)`. `pos` is the name's.
// `one` (steps 21c and 22d): under `scalar`, so one value where a list
// is wanted too (`scalar localtime`, D407).
export type Apply = { kind: 'apply'; name: string; args: readonly Expr[]; pos: Pos; bracketed?: true; one?: true };

// A call of one of the program's own subs, `name(args)` (D21, D72). `pos`
// is the name's.
export type Invoke = { kind: 'invoke'; name: string; args: readonly Expr[]; pos: Pos; bracketed?: true };

export type Use = { kind: 'use'; version: string; pos: Pos };

// `use NAME ARGS;` (D16). Which names there are, and with which
// arguments, is the checker's to say, from the table.
// (`no warnings ...;` is the pragma named `no warnings`, D67.)
export type Pragma = { kind: 'pragma'; name: string; args: readonly Expr[]; pos: Pos };

// Step 18a (D344). `use Name;` of one of the program's own files: `semi`
// is its `;`, whose line perl names when the module dies as it loads
// (T870). `package Name;`, the package of the file's subs; with `block`,
// the mark of a `package Name { ... }`, whose subs follow it in the body
// under their whole names.
// `imports` is the list of a `use Name qw(a b);` (step 18d, D350), empty
// for `use Name;` and `use Name ();`.
export type UseMod = { kind: 'usemod'; name: string; pos: Pos; named: Pos; semi: Pos; imports: readonly { name: string; pos: Pos }[] };
export type Package = { kind: 'package'; name: string; block?: true; subs?: readonly Sub[]; pos: Pos; named: Pos };

// A builtin that is a statement, `say` and `print`, and its arguments.
// With `handle`, `say STDERR LIST;` (15b), and STDOUT, and `printf` to
// either (step 21a; D218).
// With `to`, `print $fh LIST;` and `print { EXPR } LIST;` (step 21b; D278):
// the first of `args` is then what gives the file handle written to, an
// `apply` of `print handle`, worked out before the list as any first item
// is (T683).
export type Call = { kind: 'call'; name: string; args: readonly Expr[]; handle?: string; to?: true; pos: Pos };

// `exit;` and `exit EXPR;` (step 21a; D217).
export type Exit = { kind: 'exit'; value?: Expr; pos: Pos };

// An expression as a statement: an assignment, a `++` or `--`, a `my`.
// (`novalue`: `chomp(my $x = EXPR);`, which is one statement for its `my`'s
// sake and is worth nothing to a sub or a block that ends in it: perl's
// value would be how many characters `chomp` took, D130, T522.)
export type Do = { kind: 'do'; expr: Expr; novalue?: true; pos: Pos };

// `{ ... }`: a scope.
export type Block = { kind: 'block'; body: readonly Stmt[]; pos: Pos };

// `if (T) { } elsif (T) { } else { }`, one arm a test. `unless` is one arm
// with `negate`; `STATEMENT if T;` is one arm with `modifier`, its body
// the statement.
export type Arm = { test: Expr; negate?: true; body: readonly Stmt[]; pos: Pos };
// With `joined`, `EXPR or die LIST;` and its kin (step 16d, D260): a
// modifier written the other way round, whose test may declare a `my` for
// what follows, as a statement's own expression may.
export type If = { kind: 'if'; arms: readonly Arm[]; otherwise?: readonly Stmt[]; modifier?: true; joined?: true; pos: Pos };

// A loop's label, `NAME:` (D61).
export type Label = { name: string; pos: Pos };

// `while (T) { }`, and `until` with `negate`; `STATEMENT while T;` with
// `modifier`, its body the statement, which tests first all the same.
// With `post`, `do { } while T;` and `do { } until T;` (step 16d, D253):
// the block first and then the test, its body one `block`; no loop to
// perl, so no `last` or `next` is for it, and it takes no label.
export type While = { kind: 'while'; test: Expr; negate?: true; body: readonly Stmt[]; label?: Label; modifier?: true; post?: true; pos: Pos };

// `for (FIRST; TEST; EACH) { }`: FIRST and EACH are expressions with
// commas between them (D60), and no TEST is true.
export type For = { kind: 'for'; first: readonly Expr[]; test?: Expr; each: readonly Expr[]; body: readonly Stmt[]; label?: Label; pos: Pos };

// `for my $x (LIST) { }`, and spelled `foreach` (D17, D77, D80): the
// block once for each value of the list, `var` a copy of it and new each
// time round.
// `for (LIST) { }` is the same with `$_` for its variable, and `STATEMENT
// for LIST;` that with `modifier`, its body the statement (step 10b).
export type Foreach = { kind: 'foreach'; var: My; items: readonly Expr[]; body: readonly Stmt[]; label?: Label; modifier?: true; pos: Pos };

// `last;` and `next;`, with a label or without (D62). `name` is the word.
export type Jump = { kind: 'jump'; name: string; label?: Label; pos: Pos };

// A parameter of a sub (D72): `$name`, or `$` alone, which takes an
// argument and names nothing; and its default, if it has one, with the
// operator it was written with: `=`, `//=` or `||=`. `my` is the variable
// as a declaration, for the resolver. `pos` is the `$`'s.
// A slurpy parameter, `@name` or `@` alone, the last: `slurpy`, and `rest`
// its array as a declaration if it has a name.
// With `hash`, `%name` or `%` alone: what is left, as keys and values.
export type Param = { my?: My; op?: string; default?: Expr; slurpy?: true; hash?: true; rest?: MyArray; pos: Pos };

// `sub name(params) { body }`. `pos` is the word `sub`'s, `named` the
// name's, and `end` the closing brace's.
// A sub with no name (step 14) has `anon`, and a name made for it that no
// named sub can have, for the generated C.
// `exported` is a module's `sub NAME :export` (step 18d, D350).
// `returns` (step 25a, D365): `sub f(...) returns T { }`, the type of the
// one value it gives back.
export type Sub = { kind: 'sub'; name: string; params: readonly Param[]; body: readonly Stmt[]; pos: Pos; named: Pos; end: Pos; anon?: true; method?: Method; exported?: true; returns?: TypeAnn };

// Step 17a. What a sub of a class is: a `method`, a `my method`
// (`lexical`), an `ADJUST` block, the reader or the writer of a field
// (made by the parser from its attribute, a method of one statement), or
// the fields of a class, `init`, which the constructor calls with the
// places of the class's own parameters, and whose body the parser has
// made of the fields' defaults, as statements, for the walks alone. `cls`
// is the class's name.
// `bare` is a method written with no signature (an empty one of those is
// T731's).
// `classsub` is a class method, a `sub` in a class's block (D323).
// `required` is a role's `method NAME;` (step 17b), which compose.ts takes
// out. `origin` is the role a sub was copied from into a class (D332), and
// what it sees is that role's fields alone; none, the class's own.
export type Method = { cls: string; how: 'method' | 'lexical' | 'adjust' | 'reader' | 'writer' | 'init' | 'classsub' | 'required'; field?: Field; bare?: true; origin?: string };

// `field $x`, `field @a`, `field %h`, in a class's block (step 17a), with
// its attributes and its default: `op` is `=`, `//=` or `||=`. `param` is
// the name `new` takes it by.
export type Attribute = { name: string; pos: Pos };
// `origin`, as a sub's (step 17b): the role it was copied from.
export type Field = { kind: 'field'; var: My | MyArray; param?: Attribute; reader?: Attribute; writer?: Attribute; op?: string; default?: Expr; pos: Pos; origin?: string };

// `class NAME { ... }` and `class NAME :isa(PARENT) { ... }` (step 17a):
// its block holds declarations alone (D171), the fields and the subs in
// the order written, the readers and writers each after its field; `init`
// is the sub of its fields.
// Step 17b: `does`, its `:does(...)`, as written. compose.ts makes the
// class the resolver reads (D332): its body each role's fields and subs
// before its own, `roles` every role it does, and `adjusts` its ADJUST
// blocks in the order they run, its own and then its roles'. A role is a
// class of that pass's too, with `role` set, standing where the role is
// written, so that its code is read there (D335, T815, T816); no program
// can name it as a class.
// `requires` (step 25c, D388): a role's own requirements, which compose.ts
// takes out of its body and keeps here for the type each may declare.
export type Class = { kind: 'class'; name: string; isa?: Attribute; repr?: Attribute; does?: readonly Attribute[]; body: readonly (Field | Sub)[]; init: Sub; pos: Pos; named: Pos; role?: true; roles?: readonly string[]; adjusts?: readonly Sub[]; requires?: readonly Sub[] };

// `role NAME { ... }` and `role NAME :does(A, B) { ... }` (step 17b): a
// class's block (D171) less `sub`, and `method NAME;`, a required method.
// compose.ts takes every role out of the program.
export type Role = { kind: 'role'; name: string; does?: readonly Attribute[]; body: readonly (Field | Sub)[]; pos: Pos; named: Pos };

// `return;` and `return value;`.
export type Return = { kind: 'return'; value?: Expr; pos: Pos };

// `try { body } catch ($var) { handler }` (step 15; D143): `var` is the
// catch's variable, as a declaration, new each time a `die` is caught.
// `pos` is the word `try`'s.
export type Try = { kind: 'try'; body: readonly Stmt[]; var: My; handler: readonly Stmt[]; pos: Pos };

export type Loop = While | For | Foreach;
export type Stmt = Use | Pragma | UseMod | Package | Call | Do | Block | If | While | For | Foreach | Jump | Sub | Return | Try | Class | Role | Exit;

// `end` is where the file ends, for a diagnostic about what isn't there.
// Step 18a: a program of several files is one body, each file's statements
// together and in perl's order of running, the main file's last. `files`
// says where each file's are (`from` to `to`), its path as perl spells it,
// the package of its `package` line, the files it uses itself, and for a
// module the `use`s that led to it, outermost first (T855).
export type SourceFile = { path: string; from: number; to: number; package: string; uses: readonly number[]; chain: readonly Pos[]; end: Pos };
// `erased` (step 25a, D365): every token of an annotation in the file
// parsed, a type's and the word `returns`, each with its length: what
// `curlyc --erase` makes blanks of. A file's own, before the loader makes
// one program of several.
export type Program = { kind: 'program'; body: readonly Stmt[]; end: Pos; files?: readonly SourceFile[]; erased?: readonly { pos: Pos; length: number }[] };
