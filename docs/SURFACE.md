# The surface

Perl 5.42, construct by construct, and what this language does with
each. It starts from Chalk's declared subset (D4:
`docs/chalk-grammar-spec.md` in `stevan/chalk`), adds what perl5-son's
audits and Allium's triage say about cost, and applies the four ideas
of [`DESIGN.md`](DESIGN.md). Where a row cites a decision, the
decision is made; the rest is the plan's reading of the decisions, and
each step confirms its own rows when it's proposed. This file is then
kept true, as the map of what's in.

What a row can say:

- **In**: part of the design. It will be accepted, and agree with
  perl (D2), from the step named; until that step it is refused.
- **Fault**: accepted, and stops at run time where perl would have
  warned, guessed, or done something D17 to D22 cut.
- **Later**: not designed yet. Refused until the step named proposes
  what it means here, or whether it's wanted.
- **Cut**: refused, and not planned. Reopening one is a proposal.
- **New**: perl doesn't have it; an exception to D2.

Which steps are built is [`PLAN.md`](PLAN.md)'s "Where the steps stand" (D331); for a step that
isn't, "In" is a plan and not a fact. [`LANGUAGE.md`](LANGUAGE.md) is what works.
[`TRAPS.md`](TRAPS.md) has the programs that show why a row says
what it does.

"Chalk" in the last column says what Chalk's declared subset does, for
comparison: *in*, *out*, or *n/a*.

## Program and declarations

| Construct | Here | Step | Chalk | Note |
|---|---|---|---|---|
| `use v5.42;` first | In, required | 0 | in | D16 |
| `use utf8` | In | 3 | in | D16. On a line before the first character past ASCII, a comment's included (T73) |
| `use experimental 'class';`, with the pragmas | In | 17 | in | D16: perl 5.42 compiles `class` under it alone; any other feature named is refused |
| A line that starts `#!`, the first or any other | Cut | | | D33: perl takes switches from it when it is line 1, and a `# line 1` comment makes any line that (T72). After code on its line: a comment |
| A version literal hard against a comment, `use v5.42#c` | Cut | | | perl then asks for a module called `v5` (T75) |
| A comment that is a line directive, `# line 100 "file"` | Cut | | | D147, T74, T311: it changes the line and file a `die` reports. A line whose first character is `#`, then blanks, `line`, blanks and a digit |
| A carriage return, a form feed, any other control character; ^D or ^Z | Cut | | | perl takes the first two for white space, and ends the program at either of the last. Windows line endings are refused like any other carriage return; nothing converts them |
| `use Module;` of the program's own | In | 18a | in | D344: a file under an `-I` directory, found as the program compiles; at the top of the file; each file once, its statements before the using file's (T848); a cycle refused (T858); a `.pmc`, a version's directory or a file of perl's preamble under `-I` refused (T866 to T868) |
| `use Module qw(names);`, `use Module 'a', 'b';`, `use Module ();` of the program's own | In | 18d | in | D350: each name a sub the module marks `:export`, lexical to the file from the `use` on, in its packages and classes; a name not marked, a list not written out, a name imported from two modules, and a sub or a method of the file with an import's name refused (T881) |
| `sub NAME :export (...) { }` | In | 18d | | D350: a named sub of the package a module's file is named for; perl has it by `t/oracle/importer.pm`; `:export(` hard against the signature refused (T882), and in the main file, a package block, a class or a role (T883) |
| `use Module VERSION`, `Exporter`, a default list of imports, a sub named `import`, perl's own modules | Later | | in | D344.4, D347, D350: no step yet; `use List::Util qw(sum)` is a package import in perl, and that step answers for it |
| `use lib`, `FindBin` | Cut | | | D344.1: `curlyc -I DIR`, as `perl -I`; perl reads `use lib` against the directory the program runs in |
| A name of a file this file does not use itself: `Other::f(...)`, `Other->new`, `:isa(Other)`, `:does(Other)`, `isa Other`; `main::f(...)` in a module | Cut | 18a | | D344.3: perl takes it when some other file loaded it first, and dies when none did (T850, T859) |
| A C library's functions, declared and called (FFI::Platypus in the erasure) | Later | 18b | | D329: perl with FFI::Platypus installed is the oracle; to be proposed after 18 |
| `no strict`, `no warnings`, `use integer`, `use bytes` | Cut | | | D16, D412 |
| `use open ':std', ':encoding(UTF-8)';` | In | 3 | | D39: needed to print a character past ASCII, which faults without it (plain `perl` prints `é` as one byte). That one spelling, at the top |
| `use open qw(:std :encoding(UTF-8))`, `':utf8'`, any other layers | Cut | | | D39: one spelling. `qw` itself is step 16 |
| `use constant`, `List::Util`, `Scalar::Util`, `POSIX`, other core modules | Later | 18d, 23 | | D16, D344.5: refused until proposed |
| `require`, `do FILE` at run time | Cut | | out | D20 |
| `package Name;` naming a file's subs | In | 18a | out | D19, D344: a namespace and nothing more; once, at the top; in a module the name it is used by (T852) |
| A second `package` line, one below a statement, `package main`, a package of a lower-case name or one perl holds, a package declared twice or beside a class of its name | Cut | 18a | | D344, T873: one package to a file, and a block says the rest |
| `Name::f($x)`, a sub of another package; `\&Name::f`; a bare `f($x)` in the package itself | In | 18a | in | D344: brackets always; a bare name is the sub of the package it stands in (T854) |
| `Name::f` with no brackets; `Name->f` of a package; `Name::f(...)` of a class's sub or method; `main::f(...)` in a file with a package line | Cut | 18a | | D21; T854, T865, T874 |
| `package Name { subs }`, `__PACKAGE__` | In | 18a | | D344: the block holds subs and nothing else; `__PACKAGE__` a string known as the program compiles, a class's or role's name in its block |
| `__PACKAGE__->m`; anything but a sub in `package Name { }` | Cut | 18a | | D346, T875 |
| `use open` in some files of a program and not others, or below a file's first `use Name;` | Cut | 18a | | D345: perl's layer is on from where the line is compiled, and an `open()`'s is its own file's (T862, T863) |
| `BEGIN`, `END`, `INIT`, `CHECK`, `UNITCHECK` | Cut | | in | D20; `BEGIN` as evaluation is parked |
| `__DATA__`, `__END__`, POD | In | 16d | | D255: POD where a statement may begin (not after the block of a `do`, `map`, `grep` or `sort`, nor in a `for`'s brackets: T674), from `=` and a letter (T673) to a line `=cut` (T666: `=cut` alone begins it), a comment; a `# line N` in it refused (T667); `__END__` and `__DATA__` end the program there; `<DATA>` is out (D20) |
| `my $x`, `my @a`, `my %h`, `my (...)` | In | 5, 9, 12 | in | D56: `my $x` at the head of a statement, or in the test of an `if`; a name is ASCII (D55) |
| `my` under a statement modifier, right of `&&`, `\|\|`, `//`, in a branch of `? :`, or anywhere else inside an expression | Cut | | | D21, D56: perl keeps the old value, or may not reach it (T30) |
| A second `my` of a name in one scope | Cut | | | D15: perl warns |
| A variable with no `my` in sight | Cut | | | perl doesn't compile it, under `use v5.42` |
| `${name}`, `$ name` | Cut | | | D55: perl warns of the first where it could be a block (T114) |
| A variable first after `say`, `print`, `substr(` or `index(`, or after `die`, `warn`, `join`, `reverse` or `sprintf`, a blank, and a sign, a dot, a slash, a star, a percent or a less-than hard against what follows: `say $x -1;` | Cut | | | D56, D286, T111, T125, T696: a file handle, to perl, which dies or doesn't compile. Before a quote, a digit, a variable or a word, after `say`, `print` and `printf`, it is the handle written to (21b, D278) |
| `$x =- $y`: a sign hard after `=`, and a blank after the sign | Cut | | | D56, T127: perl warns `Reversed -= operator` |
| A name of more than 251 characters | Cut | | | D55, T126: `Identifier too long` |
| A statement that only has a value, `$x + 1;`; two joined by a word operator, `$x = 1 and $y = 2;` | Cut | | | D56: perl warns of most (T114); of the constants 0 and 1, a match, `undef` and `()` it is silent, `1 while COND;` among them, and the words say so (D361, D364, T938) |
| `EXPR or die LIST;`, `EXPR or return ...;`, `or last`, `or next`, and `and` likewise | In | 16 census | | D260 (amends D56, D146): `STATEMENT unless EXPR;` written the other way round; a `my` on the left is the statement's; a list assignment on the left (T670) and a modifier after refused |
| `undef $x;`, `undef @a;`, `undef %h;`, `undef $a[0];`, through a reference | In | 16 census | | D252: the assignment it is, a statement; a slice refused (T661), its value refused |
| `state` | Later | | in | D160: no probe of the census needs it, and it is one variable per closure value; proposed when something wants it (T369) |
| `our`, package variables, `$Pkg::x` | Cut | | in | D19 |
| `local` | Cut | | in | D17; parked |
| `sub name (signature) { }` | In | 8 | in | D72. At the top level of the file; not named for anything perl knows (D21, T28), nor `v` and digits (T136); called before or after it is written |
| A sub with no signature, `sub name { }` | In | 8, 14, 17 | out | D105: any number of arguments, each worked out, none seen. Anonymous subs from 14, methods at 17 |
| `@_`, `$_[N]`, `shift` or `pop` with no array | Cut | | out | D17: a sub names its arguments in a signature |
| Defaults in a signature, slurpy `@rest`, `%opts` | In | 8, 10, 12 | in | Defaults are in (D72). `@rest`, or `@` alone, is the last parameter, with no default (T182), a copy, filled at its turn (T191, D87); `%opts` so, from step 12b |
| Prototypes, `&` calls, `goto &sub` | Cut | | out | D21 |
| Anonymous `sub (...) { }` and `sub { }`, closures | In | 14 | in | D161: where a value may begin; a sub's body by step 8's rules, D105 with no signature; it uses the variables in scope, not copies (T360), new each time its `my` is reached; a new reference each time it is reached if it uses an outside variable, else one for the run (T363). `$_`, `$a`, `$b` are not seen in one (T362); `last` and `next` do not leave one (D165, T365); `my $f = sub { $f->() }` is refused (T376) |
| `my sub` | Later | | | D160: no probe needs it; a `my sub` cannot call itself by name (T369) |
| `__SUB__` | In | 14 | | D166: in a sub with no name, its own reference, in a `map`, `grep` or `sort` block inside one too; refused anywhere else |
| `__FILE__`, `__LINE__` | In | 16d | | D255: the token's own line (T665); the path compiled, printable ASCII |
| `sub f;`, a forward declaration | Cut | | | Nothing needs one (D21) |
| `no warnings 'recursion';`, with the pragmas | In | 8 | | D67: it changes nothing here, and keeps perl quiet past 100 calls deep |
| Recursion past the implementation's limit | Fault | 8 | | D68: `recursion too deep`; perl has no limit |
| A sub that ends in `say` or `print`, and its value used | In | 8 | | D70: `true`, as perl |
| A sub that returns nothing, in a list | In | 9 | | D79 (which retired D71's fault): no value, as perl; undef where one value is wanted |
| A row of dots in which a later piece calls a sub that can change a variable an earlier piece reads | Cut | | | D69, T132 |
| Signature placeholders `$`, `@`, `%`; defaults with `//=` and `\|\|=`; a default that reads an earlier parameter | In | 8 | | `$`, `$=`, `$ = EXPR` are in; each argument is copied as its parameter's turn comes, a default running in between (T144, D73) |
| A call, `name(args)`; one comma after the last argument | In | 8 | | D21, D72. An argument that is a variable is read as the sub takes it (T1) |
| A call without brackets; `f(1,,2)`; a blank between a call's name and its bracket first after `say` or `print`; a minus hard against a one-letter name | Cut | | | D21, T137, T136, T135 |
| Too few or too many arguments | Fault | 8 | | D13: perl dies, after the arguments have run |
| A named sub in a block, a loop or a sub; two subs of one name; a call of a sub the program doesn't have | Cut | | | T31, D72, D165: a sub with no name says it (14) |
| A parameter named twice; a `my` of a parameter's name in the body | Cut | | | T141: perl warns |
| `my $x = $x`: the right side sees the outer `$x` | In | 5 | | T58 |
| `my` in a condition, `if ((my $n = f()) > 3)` | In | 5 | | |
| `my (undef, $x) = ...`, `my ($x, $y);`, `my ($head, @rest) = ...` | In | 9 | | D80. An array is the last target; `my ($x, $x)` is refused (T168) |
| `my $a`, `my $b`, `my $_`; `$a` and `$b` outside a `sort` block, `$_` outside a binder's | Cut | | | D55, T61, T194: perl warns, and `sort` then misbehaves; and perl lets them by without a `my` |
| `\my $x`, `foreach \my %h (...)` | Cut | | | Not in the `use v5.42` bundle |
| Attributes other than the class ones | Cut | | | `:lvalue` among them |

## Statements and control

| Construct | Here | Step | Chalk | Note |
|---|---|---|---|---|
| `if`, `elsif`, `else`, `unless` | In | 5 | in | Braces always; a fault in a test names the line of its `if` or `elsif` |
| `unless` with `else` or `elsif` | Cut | | | D54 |
| `EXPR if COND`, `unless` | In | 5 | in | The statement is `say`, `print`, an assignment or a step; a fault in the test names the statement's line (T118) |
| `=` with a constant on its right, where a value is tested for truth: `if ($x = 5)`, `if ($x = 0 && $y)` | Cut | | | D53, T112: perl warns that `==` was meant; through `!`, `not` and `+` too, and for what it folds to a constant |
| `while`, `until`, postfix forms | In | 6 | in | D62. A `my` in the block or the test is new each time round; `while ()` is refused (T123) |
| `for (init; cond; step)` | In | 6 | in | D60, D62. A comma in the first and third parts only; `my` in the first only |
| `foreach my $x (LIST)`, `for my $x (LIST)` | In | 9 | in | `$x` is a copy, and read-only; the list is copied once; every array named anywhere in it is frozen while the loop runs, and a change is a fault (D17, D80); a range alone is counted and not built; an element or a slice past the end in the list is a fault (T161, T169), and so is a counted range within 512 of the smallest integer (T166) |
| `foreach (FIRST; TEST; EACH)` | Cut | | | D81: `for` is the loop of three parts (T122) |
| `for my $x () { }` | Cut | | | T155: perl does not compile it |
| `foreach $x (LIST)` with a variable that isn't `my` | Cut | | in | T14 |
| `for (LIST) { }`, `foreach (LIST) { }`, `STATEMENT for LIST;` | In | 10 | in | `foreach` with `$_` for its variable (D17, D80, D77). Under the modifier: what may stand before `if`, less `last`, `next`, `return` (T191) and a second modifier (T192); `for () { }` is refused (T192) |
| `$_` | In | 10 | in | Read-only (D17); seen in the block or statement of the `for`, `map` or `grep` that gives it, and not in a sub they call (T180, T15); not declared (`my $_`); read where perl reads it unwritten (D330: a named unary operator with nothing where its argument would be, `say;`, `print;`, `map EXPR`, a pattern alone); `$_[0]` is refused (T192) |
| `map { } LIST`, `grep { } LIST` | In | 10 | in | D84, D85, D87; `map EXPR, LIST` the block with that one expression (D330). A block and a list, no brackets of their own, no comma after the block; the list is copied, its arrays frozen, D77 for its scalars, T177's fault past the end; where one value is wanted, the count; list-shaped after `return` (D18); as statements too. In the block: no `return` (T174), no `last` or `next` to a loop outside it (T59); it ends in an expression, or a `say` (`true`, as D70); not a string or a number and a comma first, nor `{`, nor empty (T175, T192) |
| `foreach` over `($p, $q)` naming variables | In | 9 | in | D77: copies; refused when the block, or a sub it calls, can change a scalar named anywhere in the list (T13, T162); not for a list that is one range, whose ends perl works out once (D259, T172) |
| A closure over a loop variable | In | 14 | in | D162: a copy, and every array and hash the loop froze stays frozen for good from the moment the sub is made (T11, T361); refused when the loop's list names a scalar variable anywhere, or reads through a reference to a scalar (D166, T371); still read-only in every sub written in the loop (T372); over a loop over one range, allowed whatever its ends name (D259, T669) |
| `\` of a loop variable or `$_`; a closure over `$_`, `$a`, `$b` | Cut | | | D110 (T12); D162 (T362): to perl the second is the global, read when the sub runs |
| `foreach my ($k, $v) (%h)` | Later | 12 | | 5.36's; to be proposed |
| `last`, `next`, labels | In | 6 | in | D61, D62. Statements, not expressions (T120); only inside a loop of the same sub, as written; a label is on a loop, in capitals, and is checked as the program compiles |
| `last` or `next` with no label, straight inside a bare block | Cut | | | D59, T32: it leaves only the block, to perl |
| `last` or `next` reaching a loop from a called sub, or from a `map`, `grep` or `sort` block | Cut | | | T59, T60: perl leaves the outer loop |
| `redo`, `goto`, `continue` blocks | Cut | | out, `redo` in | |
| Bare blocks | In | 5 | in | A scope. To perl it is also a loop that runs once, which D59 cuts; a label on one: cut. An empty one is an anonymous hash to perl, and refused (T116) |
| `return`, `return LIST` | In | 8, 10 | in | D18, D72. `return;` and `return EXPR;`, with an `if` or `unless`; a statement, not an operand (T139). A list is in brackets, or one thing that is a list; to a call where a list is wanted it is every value |
| A list-shaped `return`, or last statement, reached by a call that wants one value | Fault | 10 | in | D18, T183, T16 to T18: perl gives a count, a last element, a string or undef, by the shape. By how it is written, whichever arm of `? :` or `\|\|` is taken; before anything of it is worked out |
| A sub's last statement as its value: an expression, a value alone, `say` | In | 8 | | D18, D70, T140 |
| `(...) x N` as an argument, after `return`, or as a sub's last statement | In | 9, 10 | | T143, D87: a list, as it is to perl, and list-shaped for D18 |
| Ending a sub in `if`, `unless`, a loop, a block, a statement with a modifier or `try`, and using its value | Fault | 8 | | D18, T145: perl returns the condition, or the `try`'s value |
| `wantarray` | Cut | | in | D18 |
| `die`, `try`, `catch` | In | 15 | in | D141 to D143: perl's message byte for byte, `catch ($e)` always, `return`, `last` and `next` as anywhere; a fault is not caught (D13). `die` never tested or a left operand, and `X or die` as a statement refused (D146); a message with a line in it not in a statement over several lines or a `while`'s test (D150); an uncaught `die` after an underflow faults (D151) |
| `finally`, `defer` | Later | | out | D144, T313, D221: perl 5.42 warns that `finally` is experimental, and has no `defer` without `use feature`; step 21 found nothing that needs them |
| `eval BLOCK`, `$@` | Cut | | out | D20: `try` |
| `eval STRING` | Cut | | out | D20 |
| `do BLOCK` as a value | Later | | | Machinery: a block in the middle of an expression (the census's reading, 5 of 14 freed) |
| `do BLOCK while COND`, `until` | In | 16 census | | D253 (amends D58): the block, then the test; no loop to perl (T64), so no `last` or `next` with no label in it and no label on it (T662); a `my` or a `die` in its test refused (T663) |
| `...` as a statement | In | 15 | | D145: `die "Unimplemented"`; alone, with no modifier, as perl has it (T315) |
| `given`, `when`, smartmatch | Cut | | | Not on under `use v5.42` either |
| `exit;`, `exit EXPR;`, `exit(EXPR);` | In | 21a | | D217, T506, T507: a statement, with an `if` or `unless`; its argument a named unary operator's, an operator after it refused; the status the low eight bits of a whole number; no `try` catches it. As a value: Cut |
| `say;`, `print;` with no argument, to STDOUT or STDERR too | In | D330 | | `$_` printed. `printf;` and a block that gives a handle and nothing after it, `print {$fh};`, refused (D124; perl does not compile the second) |
| A builtin's brackets and then an operator, `say (1 + 2) * 3;` | Cut | | | D21, T25: perl prints 3 |
| `say (...)` after one space, not ending on its line, or with a bracket in a string or a comment that perl's count of them trips on | Cut | | | T76, T100: perl warns. `say(...)`, hard against, may run over lines |
| `(LIST) x N`, a list repeated, where a list is wanted | In | 9 | | D80, T101. After `return` and as a sub's last statement too, from step 10 (T143); a comma list on the left of `x` where one value is wanted: Cut (T168); in a branch of `? :` or after a logical operator, a count of 1, or one perl folds as it compiles: Cut (D247, T603: perl 5.42 loses its place) |
| `print STDERR ...`, `say STDERR ...` | In | 15 | | 15b, with `warn`: `STDERR` and a list not in brackets of its own (T320) |
| `print STDOUT ...`, `say STDOUT ...`, `printf STDOUT ...`, `printf STDERR ...` | In | 21a | | D218, T500: a handle beside STDERR; `printf` to either formats. A handle in brackets, `printf(STDOUT ...)`: Cut |
| `<STDIN>` | In | 21a | | D211, T502, T508: a line or undef where one value is wanted, every line left where a list is; bytes as characters, UTF-8 under `use open` with every malformation a fault; once a line is read, a `die`'s message names it (T516). An element assigned one whose place reads or calls: Cut (D213) |
| `while (my $l = <STDIN>)`, `while ($x = <STDIN>)` | In | 21a | | D212, T501: tested with `defined`. A readline, or `=` of one, as the test of `until`, a C-style `for`, a modifier, and `while (<STDIN>)`: Cut |
| `eof(STDIN)` | In | 21a | | D214; `eof()` and `eof` alone: Cut (T509) |
| `readline`, `<>`, `<<>>`, `<FH>`, a glob `<*.c>` | Cut | | | D211, T513 |
| `chomp(my $x = EXPR)`, `chomp($x = EXPR)` | In | 21a | | D219, T512 |
| `1;` ending a module | In | 18a | | T871: a literal `1;` as a module's last statement, and nothing else of the kind |

## Operators

Precedence and associativity are `perlop`'s. Chalk's
`PrecedenceTable.pm` is a tested reading of it.

| Construct | Here | Step | Note |
|---|---|---|---|
| `+ - *`, unary `-`, `%` | In | 1 | Int overflow faults (D23); `%` on a Num truncates, step 2; unary `-` on a string that isn't a number faults |
| `/`, `**`, float literals | In | 2 | Int or Num as perl has it (D35); a whole Num from 10^15 up to 2^53 faults when printed (D36); no infinity or NaN (D37) |
| `.`, `x` on a string | In | 3 | D44. After a value a dot joins, whatever follows (T90); `x` is a word of its own (T57), its count cut to a whole number; a count below zero faults, and a result of 2^31 characters or more |
| A string where a number is wanted | In | 3 | D40: perl's silent shapes, anything else faults. An Int or a Num by how it is written; a fault where perl has two answers by the string's past (`"1e16"`, `"3.0"` in arithmetic past 2^53, `"1.99999999999999999"` as a position) |
| Unary `-` on a string | In | 3 | D40: the Num, negated; a string that starts with `+`, or isn't a number, faults (T47, T85) |
| `+ - *` with an Int of 2^53 or more that is exactly a double, beside a whole Num or a string | Fault | 3 | D45: perl has two answers, by the Int's past (T92) |
| `== != < <= > >= <=>` | In | 4 | D49. A non-number faults (D15); two integral operands compare exactly, and otherwise as floats, as in perl (T39) |
| `eq ne lt le gt ge cmp` | In | 4 | D49. A number is compared as it prints; undef faults (D15) |
| `! && \|\| //`, `not and or xor` | In | 4 | D49. Truth is perl's: undef, `""`, `0`, `"0"` are false. `&& \|\| // and or` give an operand, and don't work the right one out unless it is needed |
| An unbracketed `!` on the left of a comparison, `!$x == $y` | Cut | | D50, T115: perl 5.42 warns of a precedence problem |
| `and`, `or`, `xor` after `say`'s argument; a word operator bare in a list of arguments; an operator that binds tighter than `not` after `not (...)` | Cut | | D51: perl reads each another way (T106, T107, T109) |
| `?:` | In | 4 | Not as an lvalue |
| `= += -= *= /= %= **= .= x= &&= \|\|= //=` | In | 5 | D56. The left side is a variable, bare. On undef, `+=`, `-=`, `.=`, `\|\|=`, `//=` and `++` are perl's, silently; `*=`, `/=`, `**=`, `%=`, `x=` fault (perl warns). `&= \|= ^= <<= >>=` are in from step 22: on undef `\|=` and `^=` are perl's, silently, and the other three fault (T477) |
| An assignment to anything but a variable: `($x) = 5`, `($x = 5) = 7`, `(1 ? $x : $y) = 8` | Cut | | D17, D56: values flow, places don't; the first is a list assignment (step 9) |
| `++ --` | In | 5 | D52: by what the variable holds. A string is stepped as its number and is then a Num; one that isn't a number faults (perl's string increment is cut; its `--` gives -1 in silence); a fault where perl has two answers (T113), and on a Num of 2^53 or more, where perl warns `Lost precision` (T130) |
| A variable changed in the statement that reads it: `$x + ($x = 5)` | In | 5 | D14: read when its operator runs, as in perl (T110) |
| A concatenation whose later piece changes a variable an earlier piece reads: `$x . "a" . ($x = 5)` | Cut | | D57, T117: perl joins a row of dots as one operation and reads each piece late |
| `.=` whose right side is an assignment of a concatenation: `$t .= ($u = $x . $z)` | Cut | | D57, T129: perl 5.42 never makes the assignment |
| Chained comparisons, `1 < $x < 10`, `$a == $b == $c`, `"a" lt $s lt "c"` | Later | 4 | In perl since 5.32; refused, never read left to right (T33) |
| Mixing the non-associative operators, `1 <=> 2 == -1`, `1 .. 2 .. 3`, `0 < $o isa P` | Cut | | perl refuses each; the parser must too (T51, T52) |
| Unary `+` | In | 1 | `say +(1 + 2) * 3` is 9: perl's own way round T25. `+{` is always a hash |
| The comma operator in scalar position, `my $x = (4, 5, 6)` | Cut | | perl warns (D15). In the slots of a C-style `for`: In, step 6 |
| `-bareword` | Cut | | perl gives the string `-foo`, even under strict (T69) |
| `^^`, `^^=` | Later | 4 | New in perl 5.40 and 5.42 |
| `..` in list context | In | 9 | D80. Whole numbers, each end cut toward zero; a string or an undef for either end faults (T154: perl's string ranges are string increment); where one value is wanted it is perl's flip-flop, and refused (T151); given back by a sub to a call that wants nothing, a fault, as `(LIST) x N` and `reverse` are there (D245, T600) |
| `..` and `...` in scalar context (flip-flop) | Cut | | |
| `x` on a list, `(1, 2) x 3` | Later | 10 | |
| `& \| ^ ~ << >>` | In | 22 | D204. Numeric, as under `use v5.42`: each operand a whole number by `substr`'s rule, as its 64 bits; perl's unsigned answer, a fault from 2^63 (T474); a shift by a negative count the other way, by 64 or more 0 (T476) |
| `&. \|. ^. ~.`, the string bit operators | Cut | | D204, T46: refused by name |
| `isa` | In | 17 | |
| `=~`, `!~` | In | 19 | D234, D235 |
| `[ LIST ]`, `{ LIST }`, `\@a`, `\%h` | In | 13a | D110, D113: `{` where a value may begin is a hash; an odd list for `{ }` faults (T244); D76 holds for the items (D302, T733) |
| `\$x` (a `my` scalar, a parameter or a catch's variable) | In | 13c | D110: the variable lives in a cell, a new one each time its `my` is reached (T240), a file's from the start (T255); not a loop's variable, `$_`, `$a` or `$b` (D17, T12) |
| `\` on a loop's variable, `$_`, `$a`, `$b`, on `->$*` or `${ }` | Cut | | D110 |
| `sub { }` | In | 14 | | D161: a reference to a sub; `ref` gives `CODE`; true, defined, `==` by identity, D112's fault anywhere else |
| `\` on an element, a slice, a list, a value, a call or `my` | Cut | | D110 (T239) |
| `->[ ]`, `->{ }` | In | 13a | D107: reading through undef or what is not there faults; storing makes it (T248, D114) |
| `->@*`, `->%*`, `->$#*`, `@{ }`, `%{ }`, `$#{ }` | In | 13b | D108: wherever `@a`, `%h`, `$#a` stand; a word alone, or `{` first, in the braces is refused (D114, T254); a subscript after a postfix form too (perl does not compile it) |
| `->$*`, `${ }` | In | 13c | D108: wherever a scalar variable stands, read, assigned, stepped, a target of a list assignment; reading through undef faults, a store makes it (D107, T248); a word alone, or `{` first, in the braces is refused (D114); nothing may be subscripted or arrowed after either (perl takes an arrow: a builder's default) |
| `->( )` | In | 14 | | D163, D164, D166: its arguments, then what stands before the arrow, then the call (T370); by a call's rules (the count a fault, the context handed on, D18's fault naming `an anonymous sub`); undef `undef where a reference is wanted`, anything else not a sub's `not a reference to a sub`; to every walk a call of any sub a reference can be to (D163) |
| `@$x`, `%$x`, `$$x`, `$$x[0]`, `$$x{k}`, `$#$x`, `@$x[...]`, `@$x{...}`: dereference without braces | In | D330 | D330 (amends D108): each the arrow form, the name the reference's alone (T246), `$_` too. Refused: a third sigil (`@$$x`, `$$$x`), a blank before a subscript, an arrow after, `%$x{...}`, `::` after the name, `$$x` first after `print` and a value after it (a file handle to perl, T26) |
| A subscript after braces, `${$r}[0]`, `@{$r}[0]`, `@{$r}{...}`, `%{$h}{...}`, a blank between too | Cut | | D108: the arrow says it (T343) |
| Arrows left out between subscripts, `$a[1][0]`, `$r->[0]{k}` | In | 13a | Not after a variable: `$r[0]` is an element of `@r` |
| `$f->()()`, `$h{f}(...)`, `$a[0](...)`, `$f->()[0]` | In | 14 | | The arrow left out after a subscript or a call through a reference (T367); not after a call by name or brackets, `f()()`, `(...)(...)` (T374), and not with a blank before the bracket, nor `{` hard after a call (builder's defaults) |
| A list slice `(LIST)[i]` | In | 9 | A subscript after one is refused |
| Postfix slices `->@[...]`, `->@{...}` | In | 13b | D108: read, the one target of a list assignment (D100), `delete` of a hash's; a slice of one is allowed (perl does not warn of it) |
| Key-and-value slices `%h{...}`, `%a[...]`, `->%[...]`, `->%{...}` | Cut | | D108, D104 |
| `\&name` | In | 14 | | One reference for the run (T368); refused before `->`, `(`, `[` or `{`, which perl calls (T373); `(\&name)->(...)` says it |
| `defined &name` | Cut | | | D21: every sub is known as the program compiles |
| `->&name(...)`, how a lexical method is called | In | 17 | New in 5.42; not one of the `&` calls D21 cuts |
| `&$f()`, `&{$f}()`, `->&*`, `&name` | Cut | | D21, D165 |
| `$f(...)` | Cut | | Not perl's (a file handle to perl, which dies) |
| A string as a name (symbolic reference) | Cut | | strict refs: perl dies too |
| The file tests `-e -f -d -s -z -r -w -x NAME` | In | 21c | D400 to D402, D405: one word, a named unary operator; 1, false, or undef and errno; `-s` the size, an Int, 0 for an empty file (T978); `-r -w -x` perl's own reading of mode, owner and groups; with nothing after and the expression ending, of `$_` |
| `-s(NAME) + 1` and anything else after a file test's brackets that would join its operand; `-s("a", "b")`; `-f -e NAME`, a stacked test; `-e _`; a file test with no operand before an operator | Cut | | D400, T976, T992: perl reads on past the brackets, tests one file twice, or reads on by a table of its own. `(-s NAME) + 1`, `-e NAME && -f NAME`, `-s $_` |
| `-s` and `-z` of a file the program has open for writing, or of the file stdout goes to | Fault | 21c | D402, T980, T986: perl holds back what is written. After a collection has closed what nothing holds |
| A file test that fails, of a name ending in a newline | Fault | 21c | D401, T987: perl warns |
| A file test of a handle | Fault | 21c | D401, D112: perl asks the handle's file |
| The other file tests: `-l -p -S -b -c -t -o -O -R -W -X -u -g -k -T -B -M -A -C` | Later | | D399: refused by name until a program asks |
| `==` and `!=` between two references | In | 13a | D112: identity (T241) |
| A reference where a number is wanted: arithmetic, `< <= > >= <=>`, `==` beside a non-reference, `++`, an index, a count | Fault | 13a | D112: perl takes the address (T241, T42) |
| A reference as a string: `.`, `say`, a string, a key, `eq`, `length`, `join`, `sort` with no block | Fault | 13a | D112 |
| A block that begins with a word, a string or a number and a comma; `{` first after `say` or `print`, or in their brackets | Cut | | D113 (T243, T254): `+{ ... }` says a hash |
| `{` first in a hash's key, `$h{{ ... }}`, or first in the brackets hard after `sort`, `say`, `print`, `printf`, `sort(({ ... }), 1)`, unless a word, a whole number or a string and a comma begin it | Cut | | D304, T736: perl guesses, and does not compile the rest; `+{ ... }` |

## Data

| Construct | Here | Step | Note |
|---|---|---|---|
| Int, Num, their literals: hex, binary, octal as `0o17`, `_` between digits, `.5`, `1e3` | In | 1, 2 | D23, D38. Hex, binary and octal up to 32 bits (perl warns past that). A hex float (`0x1p3`): Later |
| Octal by a leading zero, `017`; a point with nothing after it, `1.` | Cut | | D38: `010` is 8 (T24), and `0o17` says it; a dot after a number is concatenation (T78) |
| Infinity and NaN, `9**9**9`, `"inf"`, the builtins `inf` and `nan` | Cut | | D37: a Num is finite. `float overflow`, `not a number` |
| v-strings; a number with two dots | Cut | | `say 65.66.67` prints `ABC` (T62) |
| An identifier past ASCII, with `use utf8` | In | 5 | Until there are names: a character past ASCII outside a string or a comment is refused |
| `'...'`, `"..."` with escapes | In | 3 | D43. `\n \t \r \f \b \a \e \0`, `\\ \" \$ \@`, `\xHH`, `\x{...}`, octal, `\o{...}`, `\N{U+...}`, a backslash before a punctuation mark. A character is a Unicode scalar value (D42) |
| `\q` and other unknown escapes; `\x` with fewer than two digits; `\x{}`; an octal escape cut short by `8` or `9`; a backslash before a tab or a newline | Cut | | D43: perl warns, or makes a NUL in silence (T86, T95) |
| `\U \L \Q \E \u \l` | In | 16d | D256: a run of `\U`, `\L` or `\Q` to `\E` or the end, none in another; `\u`, `\l` over the rest of the string, first in a run too; `\E` with nothing open refused (perl warns) |
| `\c`, `\N{name}`, `\F` | Cut | | D43; `\F` D256: perl folds `ß` to `ss` |
| A `$` or `@` in double quotes that begins no shape below: with a blank after it, at the end, `$1`, `$$`, `$&`, `@-`, `@_` | Cut | | D92, T34, T200, T204: a backslash says the character. perl's own variables come with the steps that have them, or not at all |
| Interpolation: `"$x"`, `"${x}"`, `"@a"`, `"@{a}"`, `"$a[I]"`, `"@a[I, J .. K]"`, `"$#a"`, `"$#{a}"` | In | 11a | D91 to D95. One value, a Str, made where it stands (T196). I is a whole number or a scalar variable (D91). An undef is a fault (D48) |
| An expression as an index in a string, `"$a[$i + 1]"` | Cut | | D91: take it into a `my`. perl reads a string's pieces late (T197) |
| After a variable in a string: `::`, `{`, a second `[`, `->` before `[ { @ $`, a character past ASCII after a bare name | Cut | | D92, D95: each is the variable going on, to perl (T199, T203, T205); braces or a backslash say what is meant. Since 13d `->[` and `->{` after a scalar, and `[`, `{`, `->[`, `->{` after an element, are a chain (D111) |
| `"$h{key}"`, `"$h{$k}"` | In | 12b | D99: the key a word or a scalar variable, hard against its braces; after it `[`, `{` and `->` before `[ { @ $` go on as a chain (13d) or are refused, and the rest is text (T227) |
| `"$h{'a b'}"`, `"$h{$i + 1}"`, any other key in a string; `"@h{...}"`, a slice in a string | Cut | | D99: to perl the braces hold code (T221); take the value into a `my`, or join |
| `"$r->[0]"`, `"$r->{k}"`, `"$a[0][1]"`, `"$h{a}{b}"`, `"$r->[0]{k}[1]"`; `"$r->@*"`, `"$r->$#*"`, `"$r->$*"`, `"$r->@[I, J .. K]"`; `"@{ CHAIN }"`, `"$#{ CHAIN }"`, `"${ CHAIN }"` | In | 13d | D111, D114. CHAIN a scalar variable with subscripts or without; each index one D91 allows, each key one D99 does. Made where it stands (T235); D107's faults, D48's and D112's inside it. What follows a chain is text unless it is `[`, `{` or an arrow before one; an arrow before `@` or `$` that is no postfix form is refused (T247) |
| In a string, after a postfix form or the braces: `[`, `{`, `->` before `[ { @ $` | Cut | | D114, T253: text after a postfix form, a subscript after braces, to perl |
| `"$r->@{...}"`, a hash's slice through a reference in a string | Cut | | D99, D111: join it |
| `"$$r"`, `"@$r"`, `"$#$r"`, `"$$r[0]"`, `"$$r[0]{k}"`, `"@$r[I, J]"` | In | D330 | As their arrow forms in a string (D111); `"@$r{...}"` and a third sigil refused |
| `"@{[ ... ]}"`, `"${\ ... }"`: code in a string; anything in the braces but a scalar variable and its subscripts | Cut | | D111 |
| `qq<...>` holding an arrow | Cut | | T352: perl ends the string at the arrow's `>` and does not compile the rest |
| `q`, `qq`, `qw`, heredocs | In | 16a | D121 to D123, D131. A bracket for the delimiter, hard against the word; `qw` a bracketed list (T260); a heredoc's terminator a word, one heredoc on a line, `~` taking the indentation off (T263). A backslash before a `qq`'s own bracket is refused (T278); `'END'` keeps every backslash (T262) |
| `q/.../`, `q!...!`, any delimiter but a bracket; `q (x)`; `<< "END"`, `<<""`, two heredocs on a line | Cut | | D121, D123: one spelling |
| `true`, `false`, `undef`, `defined` | In | 4 | D47: a boolean is 1 or 0 as a number, `"1"` or `""` as a string. D48: an undef where a number or a string is wanted faults; bare `undef` only where perl can't take what follows for its argument (T105) |
| Arrays: `my @a`, lists that flatten, `$a[i]`, negative index, `$#a`, `scalar(@a)` | In | 9 | D80. A read past either end is undef and makes nothing; a store past the end grows the array, before the start faults; `@a[one index]`, `$a[0][0]`, `length(@a)`, `defined(@a)`: Cut (T167, T168) |
| `scalar @a`, `scalar %h`, `scalar keys %h`, `scalar $r->@*` without brackets | In | 16 census | D250: an operator that binds tighter after the array or hash refused, `write scalar(...)` |
| List assignment, `my ($p, $q) = @x`, swaps, an element as a target | In | 9 | D80. The right side, then every target's index, then the stores (T158) |
| `my $n = () = ...`, a list assignment's count as a number | Cut | | |
| A list assignment as a value, `if ((my @r = f()))`, `my $n = () = ...` | Cut | | D78: a statement. perl gives the count of the right side |
| An array where one value is wanted, `"x" . @a`, `-@a`, `if (@a)`, `@a \|\| LIST` | In | 9 | Its count, as in perl (T21, T150) |
| Assigning to `$#a`, `$#{ $r }`, `$r->$#*`: `$#a = N;` | In | 16 census | D251: a statement, with `=`; N cut toward zero, a fault below -1 (T660); a change to the array for D76, D77 and the freeze; its value, `+=` and `++` refused |
| Slices `@a[...]`, `(LIST)[...]`; `@h{...}` | In | 9, 12b | As values (D80); a slice of an empty list is empty (T164); a key that is not there is undef and makes nothing; where one value is wanted: Cut, but `(LIST)[N]` (T151), N one value, which a match or a readline is not (D322, T783, T784); by one index or key: Cut (T167, T221) |
| A slice on the left, `@a[...] = LIST`, `@h{...} = LIST` | In | 12b | D100: the one target of a list assignment. The right side, every index or key, then the stores; an undef for each target the list does not reach (T228). Among other targets, and `@h{...} OP= ...`: Cut |
| `%h{...}`, `%a[...]`, slices of keys and values | Cut | | D104, D108: as the Operators row says |
| Hashes: `my %h`, `%h = LIST`, `$h{k}`, `exists`, `delete`, `keys`, `values` | In | 12a | Insertion order (D27), the one place a program may print what perl does not. A key is a string, made as `.` makes one; an undef key, and an odd list: Fault (T219). A read makes nothing, a store makes the key. `exists`, `delete`, `keys`, `values` before an operator that binds tighter, without brackets: Cut (T220, T225). `$h{a}{b}`, `$h{1, 2}`, `$h {a}`, `length(%h)`, `defined(%h)`: Cut |
| A word alone in a hash's braces, `$h{name}`, across the end of a line; `-word` there or before `=>` | Cut | | D102: `true` is the key 1 to perl there, `v65` is `A` (T223) |
| A hash where one value is wanted, `if (%h)`, `my $n = %h`, `keys %h` and `values %h` there | In | 12a | How many keys (T219) |
| A hash in the list of a `for`, `map`, `grep` or `sort` | In | 12b | Frozen while the loop runs when it is there by `values`, by itself, by a slice or by an element, and a change is a fault (D17, T217); not by `keys`, which are copies. An element or a slice there whose key is not there: Fault (T216) |
| `sub f($x, %opts)`, and `%` alone | In | 12b | The last parameter, a copy, no default. An odd number of arguments left for it: Fault, as the sub is entered (T226) |
| `delete @h{...}` | In | 12b | A list of what each key held; where one value is wanted: Cut |
| `map { $_ => 1 } @l` | Cut | | D102: the comma in the block; `map { ($_ => 1) } @l` says it (T175) |
| `each`, the iterator | Cut | | D22 |
| A hash in list context | In | 12a | Its keys and values by turns, in its own order (D27) |
| Nested data through references | In | 13a | Copies are shallow (T245); a cycle is collected (D26) |
| Writing through undef (`$h{a}{b} = 1`, `$r->[0]++`) | In | 13a | perl's (T248): only a variable or an element is made (T252), and not a read-only one (T250, D114) |
| Writing through undef with `push $h{k}->@*, 1` | In | 13b | perl's: `push`, `unshift`, `splice`, an assignment to the whole and a slice on the left make what they go through (T248, T344) |
| Reading through undef or a missing key (`$h->{a}{b}`), `exists` and `delete` through one | Fault | 13a | D107: perl creates `$h->{a}` (T231, T233) |
| Reading a whole container through undef, in a `foreach`, a `map`, `keys`, `pop`, `shift`, `->$#*` or a slice | Fault | 13b | D107 (T232): perl makes it in silence there, and dies everywhere else a read stands |
| `defined` or `length` of a whole container through a reference | Cut | | As of `@a` (T256) |
| `$r->$#* = N`, `++` of it | In; `++` Cut | 16 census | D251, as `$#a = N` |
| `ref` | In | 13a, 13c | D112: ARRAY, HASH, SCALAR, or REF when the scalar holds a reference; else the empty string (T242) |
| Reading the scalar through undef, `defined $$r` and a loop's list too | Fault | 13c | D107: perl makes `$r` in silence there (T350), and dies everywhere else a read stands |
| `reftype`, `blessed`, `refaddr` | In | 17, D324 | Imported by `use v5.42`; each a named unary operator; `refaddr`'s number is where the runtime keeps the thing, undef for no reference, and agrees with `==` (built at D324; until then refused) |
| A later part changing what a reference reaches, read through by an earlier part | Cut | | D109, D114 (T235, T236, T249): refused, in every walk over names |
| An index or key of a chain changing what holds the container before it, `$v->{f()}` with `f` assigning `$v` | Cut | | D246 (T602): perl reads or stores a freed container; refused |
| `weaken`, `unweaken`, `is_weak`, `is_tainted` | Cut | | D26; all imported by `use v5.42`, so the names are still taken (D21) |
| Typeglobs, `*name`, filehandles as barewords | Cut | | Except `STDIN`, `STDOUT`, `STDERR` |
| `=>` quoting the word on its left, `q`, `y`, `s`, `if` and a sub's name included | In | 12a | T214. The word and its `=>` on one line: across a line, Cut (D102, T224) |
| A number as a hash key, `(1.0 => "a")` | In | 12a | The key is the number as a string, `1` (T63); `010` is refused as a literal, as everywhere |
| `qw` with commas in it | Cut | | perl warns (D15) |
| `keys`, `values`, `exists`, `delete` on an array | Later | | The census's reading, (d): Stevan's |
| `$\|`, `$?`, `$.`, `$^O`, `$0` | Later | 21 | `$\|` first; the rest when wanted |
| `%SIG`, `@INC`, `%INC`, `$^W`, `` $` ``, `$'`, `@-`, `@+` | Cut | | |

## Builtins

The table of builtins (D29) is this section made exact. Types are in
Opal's notation, `docs/BUILTINS.md`.

| Family | Here | Step |
|---|---|---|
| `say`, `print` to stdout | In | 0, 3 |
| `length`, `uc`, `lc`, `ord`, `chr`, with brackets or as named unary operators (D41); `substr` (reading, 2 or 3 arguments) and `index` (2 or 3), in brackets | In | 3 |
| `sprintf`, `printf` to stdout | In | 16b | D124 to D128, D131. The format a literal; fifteen conversions, five flags, widths, precisions, stars; the count checked; a value past what perl converts exactly, or a negative zero to `%e %f %g`, a fault (T265, T267, T282) |
| A format that is not a literal (T22); `%i %D %U %O %F %a %n %p %v`, `%2$s`, size letters; a width on `%c` (T277) | Cut | | D124, D125, D131; `printf` to STDOUT and STDERR is in since 21a (D218) |
| `ucfirst`, `lcfirst`, `rindex`, `chomp` and `chop` of a variable | In | 16c |
| `substr` with 4 arguments, `scalar reverse LIST` | In | 16d | D254: a statement on a scalar variable, its value refused; D258: the list joined and reversed, an empty list a fault (T672); `reverse` where one value is wanted by context alone stays Cut (T23) |
| `uc`, `lc`, `ucfirst`, `lcfirst`, `quotemeta` past ASCII | In | 16d | D257: perl's own tables, generated from perl 5.42; `uc` of a U+0345 before a combining mark, another U+0345 among them, a fault (T664, T675) |
| `chr` of a surrogate, of a number past U+10FFFF or below zero; printing a noncharacter | Fault | 3 |
| `substr` and `index` without brackets; a sign after a named unary operator that perl calls ambiguous, `length - 5` | Cut | |
| `substr` on the left of `=` or under `\`, `vec`, `pos` | Cut | | D254 for `substr` |
| `lc` and the named unary operators that default to `$_`, with no argument | In | D330 | Where the expression ends (`;`, `)`, `,`, `}`, `]`, a modifier); before an operator refused, where perl may read on for an argument; empty brackets, `lc()`, refused |
| `join(SEP, LIST)`, `reverse(LIST)`, with brackets or without | In | 10 | D84, D87. `join`'s separator is one value, made a string always (T190), and for D76 the first item of its list (T186); `reverse` is a list, names what its list names (T185), and is refused where one value is wanted (T178); neither alone as a statement, and no `[` after their brackets |
| `push`, `pop`, `shift`, `unshift`, `splice`, `scalar`; `reverse`, `sort`, `map`, `grep`, `join` | In | 9; 10 | D80. `pop` and `shift` in brackets unless the array ends the expression, and never without an array (T152); `splice` in brackets, as a list or a statement |
| A later part of an expression or a list that can change what an earlier part names: an element, a slice, an array, `$#a`, a variable that is an item of a list | Cut | | D76 (T149, T157): perl reads it after the change. By one walk over the whole program. A match or a readline among a call's arguments makes them one list, so a scalar there is an item read late (D322, T782) |
| `say LIST`, `print LIST` | In | 9 | Each value, nothing between; every value is looked at before any is written |
| `sort` with `$a` and `$b` (see the rows below) | In | 10 |
| `any`, `all` (experimental in 5.42, and not in the bundle) | Later | 10 |
| `map EXPR, LIST`, `grep EXPR, LIST` | In | D330 | The block with that one expression in it. A bracket first refused (T180: perl takes it for all the arguments), and `=>` after the expression (`map $_ => 1, @a` maps `(1, @a)`) |
| `sort LIST`, `sort { } LIST`, `reverse sort ...` | In | 10 | D82, D83, D87. By string with no block; with one, `$a` and `$b`, read-only and the block's alone. **perl's own merge, ported: every comparison is perl's, in perl's order** (T3, T173), and stable (T4). The block's value: a whole number, a fault outside 32 bits (T173). The list is copied, its arrays frozen, D77, T188's fault past the end. Refused where one value is wanted (D84); list-shaped after `return`. A lone value is looked at for the four blocks perl throws away (T190). Given back to a call that wants nothing, skipped, as perl skips it: the list worked out, the block never run (D245, T601) |
| `sort NAME LIST`, `sort NAME(...)`, `sort $f LIST`, a word or a scalar first after `sort` or in its brackets; `sort (...)` with a blank | Cut | | T29, T189, T190, T671, D21: perl takes the first for a sub to compare by |
| `sort(LIST)`, `sort({ } LIST)`, the bracket hard against the word | In | 16 census | D262 (amends D89) |
| `@a = sort { } @a` with an undef in `@a` | Fault | 10 | T187, D87: perl sorts in place and drops what was never stored |
| `floor`, `ceil` (imported by `use v5.42`) | In | 22d | D410, T989: named unary operators, an argument always; a whole result below 10^15 an Int, a negative zero and anything from 10^15 the Num (which faults when printed, as any whole Num of that size) |
| `trim`, `indexed` (imported by `use v5.42`), `fc` | Later | 23 |
| `abs`, `int`, `sqrt`, `sin`, `cos`, `atan2`, `exp`, `log`, `hex`, `oct` | In | 22 | D201 to D203, D207. Named unary operators but `atan2`, in brackets. `int` and `abs` an Int where perl gives an integer (T470, T471); the rest a Num; `sqrt` below zero, `log` of zero or below, a negative zero to `atan2` faults (T481, T484); `hex` and `oct` take what perl takes in silence (T473) |
| `rand`, `srand`, `time` | In | 22c | D205 to D207. perl's drand48, ported (T480); `srand`'s argument an Int of 0 or more, a whole Num below 10^15, or digits (T479); `time` the clock, or `CURLY_TIME` (the virtual clock of every test) |
| `gmtime`, `localtime`: `gmtime(N)`, `gmtime N`, `gmtime` | In | 22d | D407, D408, T981, T988: nine Ints where a list is wanted, the string where one value is; a Num cut down; with no argument, of `time`, where the expression ends (before an operator: Cut, T992); `localtime` the C library's, in `TZ`'s zone |
| `gmtime` or `localtime` of a time outside the years 0 to 9999 | Fault | 22d | D407, T985: perl goes on to years of many digits, then undef and a warning |
| `sleep(N)`, `sleep N` | In | 22d | D409: an Int; under the virtual clock it moves the clock and waits for nothing. Below zero or from 2^31: Fault (perl warns, or sleeps another time). `sleep` alone: Cut (forever) |
| `times` | Cut | | D411: the machine's numbers |
| `split`, `m//`, `s///`, `tr///`, `y///`, `qr//` | In | 19, 20a to 20d | D351: `m//` at 19, `tr` and `y` at 20a, `split` at 20b, `s///` at 20c, `qr` at 20d (Later) |
| `die`, `warn` | In | 15 | D142, D148: list operators; `warn` is `true`. One reference alone is thrown as itself; uncaught, among several values, or in a `warn`, D112's fault |
| `open(my $fh, MODE, PATH)`, three arguments, `'<'`, `'>'` or `'>>'`; `open(...) or die LIST;` | In | 21b | D270, D271, D274, D290, D275, D285, D287, T685, T686, T688, T694, T698, T699: 1 or undef; the name one value by how it is written, worked out after the handle is made, and refused when it can change the variable; the variable holds a handle either way, and one it held is opened again; only plain files, a name with no NUL and no character past ASCII |
| `open` with two arguments, a bareword handle, a mode with a layer or a `+`, a mode worked out, a pipe | Cut | | D270, T690 |
| `close($fh)`, `close $fh;` | In | 21b | D277, D283: 1; of a handle that is not open, a fault (perl: false, in silence, T687) |
| `<$fh>`, `eof($fh)` | In | 21b | D281: `<STDIN>`'s rules, word for word; a read or `eof` of a handle that is closed or open for writing is a fault (D277). `<$h{fh}>`, anything but one scalar variable in the angle brackets: Cut (a glob, T693) |
| `print $fh LIST`, `say`, `printf`; `print { EXPR } LIST` | In | 21b | D278, D287, T683, T684, T697: the handle worked out before the list, which may not change what gave it (refused); a write to a handle that is closed or open for reading is a fault (D277). `print $fh (...)`, `print $fh \\...`, `print($fh ...)`: Cut |
| A file handle as a value | In | 21b | D271: a reference, `ref` gives `GLOB`; D112's faults where a number or a string is wanted |
| A file open twice, one of the two for writing | Fault | 21b | D276, T692: perl holds back what is written |
| A file whose handle for writing was dropped without `close`: opened again, to read or to write, or `-s` or `-z` of it | Fault | 21d | D413; T990, T995, T997 to T1001: when perl frees a handle is perl's to know (a cycle never; a `my` in an `if`'s test at the end of the block round it), and until then what was printed is not in the file. Until the program ends, or the file is unlinked or renamed over. A handle for reading bars nothing |
| A `die` or `warn` with no newline while a file's handle that has given a line is open | Fault | 21b | D279, T682: perl names the handle while it lives |
| An uncaught `die`'s exit status | In | 21b | D272, T680, T681: perl's errno when it is not 0 (25 after an `open` that worked, 2 after one of a file that is not there, 0 after a read met the end), else 255 |
| `binmode`, `seek`, `tell`, `fileno`, `truncate`, `read`, `getc`, `select`, `$/`, `$.`, `$,`, `$\\` | Cut | | D270 |
| `unlink(NAME)`, `rename(OLD, NEW)`, `mkdir(NAME)`, `mkdir(NAME, MODE)`, `rmdir(NAME)` | In | 21c | D403, D405, T977, T979: brackets always; 1 or 0, an Int, and errno by a failure only; a directory is never unlinked; the mode an Int from 0 to 07777 (else a fault: perl reads `"0755"` as 755 decimal) |
| `unlink` of a list, an array or nothing; `mkdir()`, `rmdir()` | Cut | | D403: perl removes each and gives how many, or reads `$_`. A loop |
| `opendir(my $dh, NAME)`, `readdir($dh)`, `closedir($dh)` | In | 21c | D404, T982, T983: `open`'s shape less the mode; 1 or undef; `readdir` the next name or undef, every name left where a list is wanted, in the system's order with `.` and `..`; assigned in a `while`'s test, tested with `defined` (D212) |
| A handle used as a file's and a directory's at once; `readdir` or `closedir` of a handle with no directory open | Fault | 21c | D404, T984: perl dies of the first and warns of the rest |
| `stat`, `lstat`, `chmod`, `chown`, `utime`, `chdir`, `link`, `symlink`, `readlink`, `glob`, `rewinddir`, `telldir`, `seekdir` | Later | | D399: refused by name until a program asks |
| `@ARGV` | In | 21a | D215, T503: an array, filled as the program starts, each argument its bytes; `my @ARGV`: Cut (T505) |
| `%ENV` | In | 21a | D216, T503, T504: a hash, filled as the program starts, read-only (a change faults); `my %ENV`: Cut (T505) |
| `$0` | Cut | | T510: the path perl was given |
| `$!` | In | 21b | D273, D284, T689, T695: a string, the system's words, in a string or alone on the right of `=` to a scalar variable, read only while the last `open` failed (else a fault); `$! = ...`, `${!}`, `%!`, `@!`, a subscript after it in a string: Cut |
| `system`, backticks, `exec`, `fork`, `wait`, `kill` | Later | a library, when proposed |
| Sockets, `getpw*` and the system databases, `select` on handles, `ioctl`, `fcntl` | Later | a library, if ever |
| `pack`, `unpack` | Later | with bytes |
| `caller` | Cut | |
| `local $_`, `$,`, `$\`, `$/`, `$;`, `$"`, `$[`, `$0` assignment | Cut | |
| `tie`, `tied`, `untie`, `dbmopen`, formats, `write`, `reset`, `dump`, `lock`, `study`, System V IPC | Cut | |

## Regexes

Perl 5's syntax and matching order, a subset, compiled by the compiler
(steps 19 and 20). A pattern is known at compile time or built from
`qr` objects that are; a construct outside the subset is a refusal
that names it.

| Construct | Here | Step |
|---|---|---|
| Literals, classes, `.`, anchors (`^ $ \A \z \Z \b \B`), `\d \w \s`, `* + ? {n,m}` greedy and lazy, groups, `(?:...)`, alternation, captures, backreferences `\1` to `\9` | In | 19 (D226) |
| `\d`, `\w` and `\s` match perl's characters, Unicode's for every string; `$` matches before a final newline | In | 19 (D226) |
| `/.../`, and `m` with a bracket hard against it | In | 19 (D227) |
| Other delimiters, `m!...!`, `m\|...\|` | Cut | D227 |
| The empty pattern, `$s =~ //` | Cut | D227 |
| A pattern alone matching `$_` | In | D330 (amends D234): `$_ =~ /.../`, with all its rules |
| A quantifier on what can match the empty string; a capturing group inside a repeated group, but the repeated group itself | Cut | D231 |
| `**` after a pattern, a `!~` match on the left of a match; `\x` and one hex digit, a count with a leading zero, a class shaped like a POSIX class without its brackets, a negated class of no character, `$#` and `\N{U+...}` before a blank in a class under `/x` | Cut: perl reads, warns of or dies at each | D239 |
| A lazy quantifier with a character past U+00FF; a count of a string inside a group repeated at least twice, `(?:ab{2}){2}` | Cut while perl 5.42 answers them wrongly (T569, T570) | D239 |
| Lookaround, possessive quantifiers, POSIX classes, `(?i)` and `(?...)` but `(?:...)`, `\h \v \R \N \X \K \G`, the flags `/a /u /l /n /p /xx` | Later | 19 |
| `/m /s /x` | In | 19 |
| `/i` | In, ASCII's: a pattern under it holds no character past ASCII, and matching a string that holds one is a fault | 19 (D230) |
| `/g` where a list is wanted | In | 19 (D233) |
| A match where one value is wanted, a boolean; where a list is, its captures | In | 19 (D235) |
| More steps of the matcher in one match than ten million and four for each instruction of the pattern at each byte of the string, which only a pattern with a backreference comes to (or one too large to remember its way through) | Fault | D232, D240, D244 |
| Named captures, `%+` | Later | 20d | D351 |
| `$1`, `$2`, `$&`, `@-`, `@+` | Cut: a match where a list is wanted gives its captures | D228 |
| `$1` to `$9`, `${1}` to `${9}` and `$&` in an `s///` replacement | In, the match being replaced; read-only; no subscript after one; no `sub { }` in an `/e`; a key or an index in the text, `$h{$1}` | 20c (D352, D364) |
| In a replacement: a group the pattern does not have, `$10` and up, `$0` and `${0}`, `\1` to `\9`, `` $` ``, `$'` and `$+`; a backslash before a bracket of the replacement's own delimiter | Cut | D352, T898, T929, T931 to T933 |
| A group that took no part, read in a replacement | Fault: undef where a string is wanted | D352, T898 |
| In an `/e` replacement: a match, an `s///`, a `split` or a `tr`; `;`, a comma, a `my`, a heredoc; nothing at all; a change of the place or what it names, or of `$1`; between slashes, a backslash before a slash | Cut | D353, D364, T899, T900, T930, T934, T936 |
| `tr///` and `y///`, with `c d s r` | In | 20a (D358): lists of characters, ranges upward and a string's escapes; the count, an Int; a change stores its string always (T911); a count reads any value |
| In a `tr` list: an unescaped `$` or `@`, an escape perl does not know there (`\d`, `\U`), a range downward, a `-` hard after a range and not last; a replacement longer than the search list; `/d` with one as long; under `/c` one of two or more, or with `/d` any; a table that makes a character below U+0100 one past U+00FF; a written replacement that makes every character itself | Cut | D358, T902, T903, T907, T910, T911, T913, T920, T922 |
| Other delimiters for `tr` and `s`, a `#` between their two parts, a blank between the word and its first delimiter | Cut | D358, D227's rule, T901, T937 |
| A changing `tr` or `s///` with no place on the left; `!~` with either; `**` after either; a count or an `r` alone as a statement | Cut | D354, D355, T918, T921, T935 |
| A changing `tr` or `s///` on `$_` or a loop's variable | Cut: read-only; `/r` and `map` | D360 |
| `s///`, `s///g`, `s///r`, the place, the value | In | 20c (D352 to D355, D364): every match found first; the place stored once, only when something was replaced (T900, T906) |
| `split`, its pattern `/.../` or `m{...}`, a string of one space (awk's way) or of characters no pattern reads; `//`; `^` alone as `/^/m`; an Int limit; perl's unseen limit of a list assignment; where one value is wanted, how many; of `$_` with no string | In | 20b (D356, D357, D359; T891 to T895, T915, T919, T923, T924) |
| `split` with a string a pattern reads (`"."`, `"\\."`), a pattern in a variable, `/g`, anything but a comma after the pattern, a fourth argument; a limit of constants not written as a number; where one value is wanted, a pattern that captures; alone as a statement | Cut | D229, D356, D357, D359, T912, T916, T939 |
| A limit of `split` that is not an Int | Fault | D357, T908 |
| `qr//`, `\Q$x\E` in a pattern, and interpolating one into a pattern | Later | 20d (D351, T909) |
| A variable in a pattern; a string interpolated as a pattern | Cut | D229 |
| `while ($s =~ /x/g)`, a `/g` match where one value is wanted, `pos`, `\G` | Cut | D233 |
| `s///e`, one expression | In | 20c (D353) |
| `s///ee`, `(?{ })`, recursion, backtracking verbs | Cut | D20 for `/ee` |
| Unicode properties, `\p{...}` | Later | when proposed |

## Classes

`feature 'class'` as perl 5.42 has it (D19).

| Construct | Here | Step |
|---|---|---|
| `class Name { }` | In | 17 |
| `class Name;`, with no block | Later | | D174 |
| A `my`, a statement or a `use` in a class's block | Cut | | D171, T408, T411: a class's block holds `field`, `method`, `my method`, `ADJUST` and `sub` |
| `sub NAME (...) { }` in a class's block: a class method | In | 17a, D323 | A sub of the class, called with the class's name first; it sees no field, no `$self`, no `__CLASS__`; named as a method may be and as a top-level sub may be (T785 to T788); a name is a method or a class method in the whole program |
| `NAME->m(...)`, `__CLASS__->m(...)` in a method, `$c->m(...)` and `$c->new(...)` on a class method's first parameter | In | D323 | The first found as the program compiles, the others as it runs among the classes at or below the one written in, a parent's class method too (T789, T790); the first parameter read-only; a class with no such class method a fault |
| A class method called on an object, `$obj->m`; a method on a class's name, `P->m`; `$c->SUPER::m`; `my $d = $c; $d->new` | Cut | | D323, D173: perl hands the object over, dies, or names a class by what a value holds |
| `field $x`, `field @a`, `field %h`, defaults | In | 17 |
| `:param`, `:reader` | In | 17 |
| `:writer` | In | 17 | D174 |
| `method name (signature) { }`, `$self`, lexical methods | In | 17 |
| `ADJUST` | In | 17 |
| `:isa(Parent)` | In | 17 |
| `Name->new(k => v)`, `$obj->method(...)` | In | 17 |
| `Name->new` given an odd count, an unknown name, a required one missing, or a name twice | Fault | 17 | D178, D187, T402 to T404, T435: found before any of the construction runs; perl warns, dies late, or lets the last win |
| The order of construction: every field of every class from the root down, then every `ADJUST`, each argument copied at its field's turn | In | 17 | T400, T427, D187: perl's, for 17a; kept, D340 leaving the construction protocol's hooks out |
| `$obj->$name(...)`, a method chosen by a string; a class named by a string | Later | 17 |
| `$obj->m` and `Name->new` without brackets | In | 17 |
| `$obj->m (...)`, a blank before a method's bracket | Cut | | the builder's default (17a), as for a call through a reference |
| `->&name` of a `my method`, on `$self`, below its declaration | In | 17 | D178, T424 |
| `->&name` on anything but `$self`, above its `my method`, in the my method itself, or of a public method | Cut | | D178, T424; D300, T730: perl does not see a `my method` in its own body |
| `method hook { }`, empty and with no signature, called where a list is wanted | Fault | 17 | D301, T731: perl gives the object and the arguments back; for nothing or one value it runs |
| A method, a reader or a writer named `_` or `SIG`; `sub A::f` | Cut | | D300, T732, T734: perl keeps the two names in `main`; a sub has a plain name |
| `substr` of two or three arguments among a call's arguments or in a list, before what changes its string | Cut | | D303, T735: a place to perl, read late |
| `field $x //= E` or `||= E` with no `:param` | Cut | | the builder's default (17a): perl takes it as `=` |
| An attribute with a blank after its colon or in its brackets, empty brackets, an attribute twice | Cut | | D178, T434 |
| A method named for a builtin, `method keys` | In | 17 |
| `$self->SUPER::m()` | In | 17 |
| `$self->next::method()`, `Name::m($obj)`, `method m;` with no block | Cut | | T417, T411, T419 (17b takes `method m;` in a role, D333) |
| `$obj->new`, `ref($self)->new` | Cut | | D173: `Name->new`, and `__CLASS__->new` in a method |
| `$obj->isa(...)`, `->can`, `->DOES`, `->VERSION`; a method of those names or `new`, `DESTROY`, `AUTOLOAD`, `import`, `unimport` | Cut | | D19, T409, T416: `isa`, the operator |
| An assignment to `$self`; `$self` as a parameter, a `my` or a field; `\$self` | Cut | | D175, D178, T413, T430, T432 |
| A bare call of the program's sub in a class, `helper(1)` | Cut | | D178, T422: perl looks it up in the class's package |
| `main::NAME(ARGS)` in a class | In | 17 | D178, T422 |
| A method, reader or writer named for an import of `use v5.42`, a special block, or a class | Cut | | D178, T423, T425 |
| A class's name with a part that does not begin with a capital letter, or that perl already holds | Cut | | D178, T426 |
| A class named `Object`, `Role` or `Class`, or one after `isa` | Cut | | D177, T415: held back until step 28 |
| `method name { }` with no signature | In | 17 | D105 |
| A parent's field read in a subclass; `:isa` of a class the program doesn't define | Cut | |
| `:param(name)`, `:reader(name)`, `my method` | In | 17 | |
| `class Name VERSION`, `:isa(Name VERSION)` | Later | | D174 |
| `__CLASS__`, `isa`, `ref($obj)`, `blessed`, `reftype` | In | 17 | D176: an object's class's name, and `OBJECT` |
| `DESTROY`, `AUTOLOAD`, `can` to fetch code, `bless`, `@ISA`, overloading | Cut | |
| `role NAME { ... }`: `field`, `method`, `my method`, `ADJUST`, and `method NAME;` (required); `:does(A, B)` on a class or a role; composed into each class that does it in the roles perl's order (T799). perl 5.42 has none: refereed by the roles perl (D181, D186, D334) | In | 17b | D332, D333, D335 |
| `EXPR does ROLE`: an object answers, undef is false, anything else a fault | In | 17b | D333, T805, T810 |
| `sub` in a role; `SUPER::` in a role; `role NAME;`, `role NAME VERSION`, `:isa` on a role; `R->m` of a role | Cut | | D333, T421, T433, `17b-*` |
| `does $name`, `$o does SomeClass`, `$o isa SomeRole`; `->does(...)`, a method or sub named `does` | Cut | | D333, T806, T807 |
| A role a class reaches by two paths, through two roles or a role and its sub-role: taken once | In | 17b | T813, T814, D336: the mended roles perl composes it once, and 17b agrees |
| A sub, method, reader, writer or class method named as a role; a class's reader or writer beside a role's method, reader or writer; a role reading its sub-role's field | Cut | | D335, T817, T818, T824 |
| A parameter's name twice in what a class is made of; a role a parent already does; `:does(R, R)`; a method twice in a role; a class's reader beside a role's method | Cut | | D333, T801 to T804: perl dies at construction, runs code twice, or takes it in silence (a `:param` reached through two paths is In since D336, T800) |
| `class Object`, `role Role`, `class Class`: every class and role an instance of one, made by the runtime (D182) | New | 17 |
| `class NAME :repr(SCALAR)`, `:repr(ARRAY)`, `:repr(HASH)`, `:repr(CODE)`: an instance that is a blessed scalar, array, hash or sub, its block a class's less `field` (D180). perl 5.42 has none: refereed by a translation to blessed packages (D338, `tools/repr-referee/`) | In | 17c | D339, D340, T829: the class is the referent's; `reftype` perl's (T835) |
| A representation's `new`: a copy of the one value, the list or the pairs, or for `CODE` the code given, held, and called through the object; then every `ADJUST`, root first | In | 17c | D340, D341, T830, T837: never the caller's own code blessed; `__SUB__` the code given |
| A representation's `new` given a wrong count, a key twice, undef or a reference, or an odd count of a hash's pairs, or not code for `CODE` | Fault | 17c | D340, D341, T833, T839: perl's hash assignment takes the last key in silence |
| `:repr(STR)`, `:repr(INT)`, `:repr(NUM)` and any other name; `:repr` beside `:isa`; a class with a representation and one without `:isa` each other; `field` or `:does` in a class with a representation or its subclass | Cut | | D339: perl cannot tell a string's scalar from a number's (step 26's types can) |
| A class or role named `SCALAR`, `REF`, `ARRAY`, `HASH`, `CODE`, `GLOB`, `LVALUE`, `FORMAT`, `IO`, `VSTRING`, `REGEXP`, `INVLIST`, `OBJECT`, `UNKNOWN` or `Regexp` | Cut | | D341, T838: perl's `isa` is true of such a name for any instance of that reftype, whatever its class |
| `sub :isa(CLASS) (...) { }`, a sub made an instance; a class's hooks into construction (`BUILDARGS`, `CREATE`, `REPR`) | Cut | | D340, T834: perl refuses the first; the hooks wait for a program that needs one, as `DEMOLISH` (D184) |
| `DEMOLISH` (D184) | Later | |
| A metaobject protocol: introspection while the program runs; no change to a class while it runs, and wrapping or replacing a method only as the program compiles (D183) | New | 28 |

## What the erasure removes

Type annotations (step 25a; D365 to D373), which `curlyc --erase`
makes blanks of. A program with none is as it was.

| Construct | Here | Step |
|---|---|---|
| A type before a scalar where it is declared: `my Int $n`, `my (Int $a, Str $b)`, `for my Int $i (...)`, a parameter, `field Int $n` | In | 25a (D365) |
| `returns T` after a signature, or after the name of a sub or a method with none; on a sub with no name | In | 25a (D365, T941: not Perl 6's `-->`, which is Perl already) |
| `Int`, `Num`, `Str`, `Bool`, `Any`, `Maybe[T]`, `ArrayRef`, `HashRef`, `CodeRef`, and the name of a class or a role of the program | In | 25a (D366, D367): a type is the value's tag, and nothing is converted |
| A value of a type that may stand for the place's | In | 25a (D368) |
| An `Any`, or a `Num` reaching an `Int` | In, and tested as the program runs: `fault: type: $n is Int, and was given a Str` | 25a (D368, T947) |
| A value of any other type reaching a typed place: a `Str` an `Int`, a `Maybe[T]` a `T`, an `Int` a `Bool` | Cut | D368 |
| `my Int $n;` with no value; a typed field with no default and no `:param`; `return;` in a sub with `returns` | Cut | D369, T951 |
| A sub with `returns` that gives back other than one value, or one that is not of the type | Fault, as it leaves | D368, T943, T951 |
| `\$n` of a typed `my`, parameter or field | Cut | D370, T954 |
| `chop`, `substr` of four arguments, `s///` and a changing `tr` of a variable whose type does not hold a string; `open` into a typed variable; `++` of a `Bool` | Cut | D368, T949, T955 |
| `my CLASS $x`, perl's typed lexical | In, as a type: with no value, or as perl's list `my CLASS ($a, $b)`, Cut; given what is no object of the class, Fault | 25a (D365, T945) |
| A class, a role or a package named `Int`, `Num`, `Str`, `Bool`, `Any`, `Maybe`, `ArrayRef`, `HashRef` or `CodeRef` | Cut | D366, T946 |
| A type on an array, a hash, a slurpy parameter or an array or hash field: `my Int @a`, `my Str %h`, `my Shape @shapes`; an element of its type or undef | In | 25b-i (D374, D375, D378) |
| A value stored in a typed container that is not of its type, through its name or any reference to it | Fault: `type: an element of an Int array was given a Str`; a plain value written there, Cut | 25b-i (D374, D379) |
| A read of an element of a typed container, a `Maybe[T]`: written at a typed place | In, and tested there; through `?:` or `\|\|`, Cut (`//`) | 25b-i (D376, T958) |
| `my CLASS @a`, perl's typed lexical of an array | In, as a type: each element stored is held to the class | 25b-i (T963) |
| `ArrayRef[Int]`, `HashRef[Str]`, `Maybe[ArrayRef[Int]]`: a reference to a container whose stamp is the type exactly; `\@ints` is one, and `[ ... ]` or `{ ... }` written at a typed place is made with the stamp | In | 25b-ii (D377, D382) |
| A reference to a container of another stamp or of none at a place typed `ArrayRef[T]`: `total(\@plain)`, an `Int` array as `ArrayRef[Num]`, a `[ ... ]` that came through a variable, `?:`, a method's argument or `new`'s pairs | Fault: `type: $r is ArrayRef[Int], and was given an ArrayRef whose array has no type`; one whose own type is another, `my ArrayRef[Int] $r = \@strs`, and a plain value in the brackets that cannot go, Cut | 25b-ii (D377, D379, D382) |
| A type inside a type, `ArrayRef[ArrayRef[Int]]`, `my ArrayRef[Int] @rows`; `my Maybe[Int] @a`, `ArrayRef[Maybe[Int]]` | Later; Cut | D379; D375 |
| A method call through a typed receiver, `my Shape $s; $s->area`: the type its method declares, a `Maybe[C]` receiver as a `C`'s; its arguments, and the pairs of `NAME->new`, held where written, a `[ ... ]` there made with the stamp | In | 25c (D383, D386, D387) |
| A method the receiver's written type does not have, `$s->side` of a `Shape` when `side` is `Square`'s | Cut: `Shape has no method side`; through a variable with no type, In; never of `$self` or what `new` gives | 25c (D384, T969) |
| A class whose method does not keep to a declaration above it, a parent's or a role's: another return type, no `returns`, another parameter type | Cut: `class C: the method m, its own, returns Str, and class A's m returns Int` | 25c (D385, T964 to T966) |
| `method name returns Str;`, what a role's requirement returns | In; a signature on a requirement, Cut (perl's syntax error) | 25c (D388) |
| A sub's own type, `CodeRef` with its insides | Later | D389 |
| A typed variable narrowed by a test: a `Maybe[T]` a `T` inside `if (defined $v)`, after `return unless defined $v;`, in an arm of `?:` and on the right of `&&`; by `isa` and `does` to what is under its type; `$v //= E;` of an `E` of the type | In, up to the first statement that writes the variable | 25d (D391 to D395) |
| A variable a sub, a closure, a method or a default writes; a field; an element | Not narrowed: 25a's refusal, which says why of the first | 25d (D391, D392, T973) |
| `while (my Str $line = <STDIN>)`, a typed loop over input | In: a `Str` in the body, tested there | 25d (D396) |
