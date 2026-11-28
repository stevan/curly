# Curly

Curly is a cleaned-up Perl 5 with a runtime of its own. A program it accepts is
Perl 5.42 once its annotations are erased, and prints what perl prints
unless it stops loudly first; what Perl has that the language cuts is a
compile error or a fault, never a different meaning. The compiler is
TypeScript run by Node as it is, and emits C that links with a C
runtime. The driver is `curlyc`, and a program is a `.pl` file.

## Status

**Steps 0 to 16 of [`docs/PLAN.md`](docs/PLAN.md) are done (16d and what the census's reading asked for with them), 17a, 21a and 21b, and 22a to 22c** (the end of this section has them)
(2026-11-24 to 26, all by Fable 5.2). **The language** is `use
v5.42;`, then `use utf8;` and `use open ':std', ':encoding(UTF-8)';`
if wanted, then statements: `say EXPR;` and `print EXPR;` (brackets
or not), `my $x;`, `my $x = EXPR;`, an assignment, `$x++` and its
three kin, a block, `if (...) {...}` with `elsif`s and an `else`,
`unless (...) {...}`, `while (...) {...}`, `until (...) {...}`, `for
(FIRST; TEST; EACH) {...}`, a label before a loop, `last;` and
`next;` with a label or without, `STATEMENT if EXPR;` or
`unless`, `while`, `until`, and from step 8 `sub NAME(PARAMETERS)
{...}` at the top level, a call `NAME(ARGUMENTS)` as a statement or a
value, `return;` and `return EXPR;` in a sub, and `no warnings
'recursion';` with the pragmas. An
expression is a number, a string, `true`, `false`,
`undef`, a variable, brackets, unary `-` `+` `!`, `++` and `--`,
`=` and `+= -= *= /= %= **= .= x= ||= &&= //=`,
`+ - * / % **`, `.` and `x`,
the comparisons (`== != < <= > >= <=>`, `eq ne lt le gt ge cmp`),
`&& || //`, `? :`, `not and or xor`, and the builtins `length uc lc
ord chr defined` (perl's named unary operators, D41) and `substr` and
`index` (in brackets), with perlop's precedence
([`docs/LANGUAGE.md`](docs/LANGUAGE.md)). **A number is an Int (64
bits, signed) or a Num (a finite double)**, and which one an
operation gives is perl's own rule (D35): it is done on whole numbers
when both operands are *integral* (an Int, or a whole Num below 2^53)
and on doubles otherwise; `/` gives a Num, except an Int past 2^53
divided exactly; `**` gives a Num for a base that is a power of two,
an exact Int when the base's bits times the power are at most 64, and
C's `pow` otherwise; `%` cuts a Num to its whole part. **A Str is
Unicode scalar values** (D24, D42), immutable, UTF-8 inside, counted
in characters. **A string where a number is wanted** (D40) is one of
the shapes perl takes in silence, or `not a numeric string`: digits
are the Int; an exponent gives the Int if whole and below 2^53, a
fault if whole and larger, else the Num; a point gives the Num, and a
whole one below 2^53 (`"3.0"`) is *soft*: float arithmetic beside an
integral operand, and a fault if either number or the exact answer
reaches 2^53; and where a whole number is wanted, a string with a
point whose digits before it aren't its number cut down faults
(T103). **perl has two answers in those places, by what was
done with the value before, and a value here has no past**: that is
the reason for every fault that says `two answers` or `two values`,
and for D45, which amends D35: in `+ - *`, an Int of 2^53 or more
that is exactly a double faults beside a whole Num or a string (T92).
**A boolean** (D47) is a kind of its own: the Int 1 or 0 where a
number is wanted, `"1"` or `""` where a string is, in silence, as
perl has it. **undef** (D48) faults where a number or a string is
wanted, printing included; `defined`, `//`, the tests of truth and
`length` take it. **A variable** (D55, D56) is `$name`, ASCII, not
`$a`, `$b` or `$_`; declared by a `my` that begins a statement or
stands in the test of an `if`; seen from the next statement to the
end of its block; and **read when the operator it is an operand of
runs** (D14), as perl reads it: `$x + ($x = 5)` is 10. What is "the
variable itself": `$x`, `($x)`, `+$x`, an assignment, `++$x`, and
whichever operand `|| && // or and ? :` give; `$x++` and everything
else are values. **`++` and `--`** (D52) go by what the variable
holds: an Int by one or `integer overflow`; undef to 1 or -1; a
boolean to the Int; a Num as `+ 1` would (`--` always leaves a Num);
a string as its number, and then a Num; and a fault where perl has
two answers by the variable's past (a string of digits that begins
with a zero under `++`, a whole-number string at 2^53, `--` on a
whole Num reaching 2^53), and on a Num of 2^53 or more, where perl
warns `Lost precision` (T130). An undef on the
left of `+=`, `-=` and `.=` is 0 or `""`, as in perl. **A loop**
(D58 to D62) tests first, a statement under `while` or `until` too;
a `for`'s first and third parts are assignments and steps with
commas between (the only commas there are), its first a `my` too,
which is one variable for the whole loop; a `my` in a loop's block,
or in a `while`'s or `until`'s test, is new each time round (T119).
`last` and `next` are statements, taking a label, an `if` or an
`unless` and nothing else; a label is on a loop, in capitals, and a
`last` or `next` is tied to its loop as the program compiles. **A
bare block is no loop** (D59): to perl it is one that runs once, and
a `last` with no label inside one leaves only the block, so that is
refused. A fault in a loop's test or its third part names the loop's
line. **Memory** (D26, D63 to D66) is collected: a string the program
can no longer reach is freed, and nothing a program prints can tell.
`out of memory` is a fault. Every compiled program reads three
environment variables as it starts, each a whole number and 0 or
unset for off: `CURLY_GC_STRESS=N` (a collection at every Nth
allocation), `CURLY_GC_POISON=1` (a collected string's memory is
never used again), `CURLY_HEAP_CAP=BYTES`. **Comparison** (D49) is D35's question again: two
integral operands exactly, otherwise as doubles; strings character by
character, a number as it prints. Truth is perl's (false: undef,
`false`, zero, `""`, `"0"`). `&& || // and or` give an operand and
work the right one out only if it is wanted; `? :` works out one
branch. **Faults** (D13): `integer overflow`, `float overflow`, `not a
number` (D37), `division by zero`, `modulus by zero`, `modulus of a
number outside the integers`, a whole Num from 10^15 up to 2^53 made
a string (D36: `+ 0` makes the Int); `not a numeric string`, the
two-answer faults above, a minus before a string that starts with
`+`; `substr outside of string`, `negative repeat count`, `repeated
string too long`, `not a character`, `uc` or `lc` of a character past
ASCII, a whole number wanted that isn't an Int; `undef where a number
is wanted`, `undef where a string is wanted`; printing a character
past ASCII without `use open` (D39), or a noncharacter. A fault names
the line its statement starts on (D34).
**Literals**: numbers as D38 (decimal; `1.5`, `.5`, `1e3`; `0x1F`,
`0b101`, `0o17` up to 32 bits; `_` between digits); strings as D43
(`'...'`; `"..."` with `\n \t \r \f \b \a \e \0`, `\\ \" \$ \@`,
`\xHH`, `\x{...}`, octal, `\o{...}`, `\N{U+...}`, a backslash before
a punctuation mark). **Refused**: a leading zero (`017`), `1.`, a
literal too large for its kind, a number hard against a letter, digit
or dot (T62, T78); an unescaped `$` or `@` in double quotes (T34), an
escape perl warns about or that needs interpolation (T86, T95); a
character past ASCII outside a string or a comment, or on any line up
to the one that says `use utf8;` (T73); a file that isn't UTF-8; `say
(1 + 2) * 3;` (T25); `say`, one space and a bracket, unless the
brackets close on that line counted as text, one in a string too, and
`;` follows (T76, T100); `(...) x N` as the whole argument of `say`,
which is a list to perl (T101); `"ab" x3` (T57); `substr` without
brackets; `length - 5` (T94); two comparisons of one row with no
brackets, which perl chains (D50, T108); bare `undef` before anything
perl could take for its argument (T105: `undef * 2` is undef of a
glob); `and`, `or`, `xor` after `say`'s argument (T106), any word
operator bare in a list of arguments (T109), an operator that binds
tighter than `not` after `not (...)` (T107), all D51; an unbracketed
`!` on the left of a comparison, which perl 5.42 warns of (T115);
`^^`, `~~`; any
pragma or spelling of one outside D16's list; `--`,
every operator of perl's that isn't in, as the longest token perl
would take (T27); a line that starts `#!` (D33). **Refused at step
5**: a variable first after `say`, `print`, `substr(` or `index(`, a
blank, and what could begin a value, `say $x -1;` (a file handle, to
perl: T111, T125); `=` with a constant on its right, or what perl
folds to one (`0 && $y`), where a value is tested for truth, through
`!`, `not` and `+` too (D53, T112); `$x =- $y` (T127); a name past
251 characters (T126); a modifier after `say (...)` that is not on
the bracket's line (T128); `unless` with `else` or `elsif`
(D54); `${x}`, `$ x`; a second `my` in a scope, a variable with no
`my`, `my` under a modifier or where it may not be reached; a
statement that only has a value, or two joined by a word operator
(`$x = 1 and $y = 2;`); an assignment to anything but a bare
variable; a step on anything but a variable; an empty bare block
(T116); and **D57**: a concatenation in which a later
piece changes a variable an earlier piece reads, because perl joins a
row of dots as one operation and reads each piece late (`$x . "a" .
($x = 5)` is `5a5`, T117), and a `.=` whose right side is an
assignment of a concatenation, which perl 5.42 never makes (T129).
**Refused at step 6**: `last` or `next` outside a loop, with a label
no loop round it has, or with no label and a bare block nearest
(D59); either as a value, `$done and last;`, or followed by anything
but a label, `;`, `if` or `unless` (T120); a label in small letters,
with a blank before its colon, or on anything but a loop (D61);
`while ()` (T123); `do {...} while` (D58); a `for` with no
semicolons, and `foreach` (steps 9 and 10); a comma in a `for`'s
test, a part of a `for` that only has a value, a `my` in its test or
third part (D60); `redo`, `continue`.
**The compiler**: `lexer.ts` (the whole file, a line and column on
each token, every character checked there; it knows whether a value
or an operator comes next from the token before, T90), `parser.ts`
(precedence climbing over perlop's table), `ast.ts` (`int`, `num`,
`str`, `constant`, `var`, `my`, `assign`, `step`, `unary`, `binary`,
`ternary`, `apply`, `invoke`, and step 11a's `interp`; `use`, `pragma`, `call`, `do`, `block`, `if`,
`sub`, `return`,
`while`, `for`, `foreach`, `jump`; and step 9's `array`, `myarray`,
`elem`, `lastindex`, `list`, `slice`, `arrayop`, `listassign`, and step
10's `listop`, `binder` and `sort`, and step 12a's `hashop`, with a `hash` flag on `array`, `myarray` and `elem`),
`resolver.ts` (each variable to its `my`, and each `last` and `next`
to its loop, by number; it runs before the checker), `checker.ts`, `codegen.ts`, `names.ts` (the statements, the builtins
by shape, the constants, the pragmas, and all 25 rows of perlop's
table, of which fifteen are live, each operator with what the passes
need of it), `errors.ts`, and the driver `bin/curlyc.ts` (D3,
D29). **The generated C** is straight-line (D31): each operation a
statement with its result in a temporary, operands left before right,
the statement's line stored in the context first; a Num literal goes
over as its 64 bits, a string literal as a constant with its bytes
and characters counted; an operand that may not be worked out (the
right of `&&`, a branch of `? :`) is an `if` round its statements; a
variable is a C local in the C block of its scope, never copied to a
temporary, and where an operator gives one of two operands the C
keeps a pointer to it, the statement's temporaries all declared at
its top; a loop is `for (;;)` with its test inside it and its block
in a C block of its own, and `last` and `next` are each a `goto` to
a label after the loop or at the end of its block, the only jumps
there are but for `return`, which puts its value in a C local and
jumps to the one place its function closes its frame. **A sub is a C
function**, handed its context and a pointer to each argument, or
NULL; the file's variables are the first slots of the file's frame,
reached from a sub through the context (`g[n]`); the line is stored
again after every call. **Every variable and temporary is a slot of its
function's frame**, `f[n]`, the variables first, each at its depth
among those in scope, then the temporaries, which each statement
numbers again from the first (D66). **The runtime**:
the two-word value (D25),
the context first in every call (D28), every operator
checking its operands' tags. **The collector** (step 7) is a mark
over every slot of every frame and a sweep of the heap's list, in
`rt_collect`; a collection can happen only inside `str_new`, before
the string is made. **The rule the whole runtime keeps: a value
still in use is in a slot whenever a collection can happen.** So a
runtime function allocates at most once, as the last thing it does,
or opens a frame of its own (none needs to yet; lists will, at step
9); a number as a string is a scratch string on the C stack and is
never returned; and a string is read through `alive`, which stops
with `internal:` (exit 2) if it was collected, and is called again
after an allocation by the four functions that read an operand
then. **Tests**: golden 000 to 009 (step 0);
010 to 026 from `t/models/arith.py` and 030 to 038 by hand (step 1);
040 to 078 from `t/models/num.py` and 080 to 093 by hand (step 2);
100 to 169 and 180 to 191 from `t/models/str.py` (about 15,000 lines
on which the model and perl agree, and 62 programs that each fault
once), 170 to 179 by hand with perl's answers, 200 to 237 refusals
by hand (step 3); 300 to 307 and 320 to 359 from `t/models/bool.py`
(about 13,000 lines, and 40 programs that each fault once), 360 to
364 by hand with perl's answers, 380 to 407 refusals by hand (step
4); 500 to 504 and 520 to 546, 550 to 554 from `t/models/var.py`
(about 5,000 lines, and 32 programs that each fault once), 560 to 565
by hand with perl's answers, 547 to 549 faults whose line is the
point, 570 to 613 refusals by hand, and from the review 552 to 554,
566 and 614 to 624 (step 5); 700 to 703 and 720 to 732 from
`t/models/loop.py` (about 3,900 lines, and 13 programs that each
fault once), 740 to 743 by hand with perl's answers, 750 to 791
refusals by hand (step 6); 800 to 807 the cap tests, a gigabyte of
garbage each under 16 MB and the cap's own faults, and 810, a made
string in every kind of slot (step 7; no model: there is no second
derivation of what a collector frees); 116 unit tests now, the runtime's
own in C (`collect.c` drives the collector by hand) and three of the
test runner itself (`t/harness/`); 900 to 904 and 920 to 939 from
`t/models/sub.py` (about 1,100 lines, and 21 programs that each
fault once, 919 the first), 940 to 942 by hand with perl's answers, 943 to 946 the
limit on depth from both sides and two faults whose line is the
point, 947, 948 and 950 to 999 refusals by hand (step 8), and two more unit tests
in C (`deep.c`: what a frame counts for, and the stack check). **Every golden test runs with a
collection at every allocation, poison, and a cap of 256 MB** (D64,
D65; `t/knobs.sh`, which `t/run.sh` sources and `t/checks.py` reads);
a test says otherwise in its `# env:`. **The oracle
check** (`t/checks.py oracle`, D10) holds every test to perl 5.42 by
its kind, **run plain, with no switches** (D39), and has 44 tests of
its own in `t/checks/` (52 since step 12a); its seeds are eight of 64 hex digits
(`PERL_HASH_SEED=1` to `8` are nearly one seed to perl). Its reading
rule for hashes is by pattern and errs toward rejecting; step 12a
met it first, and mended it. Green under gcc, clang, and UBSan with ASan (`make sanitize`,
which since step 7 runs the suite twice, with poison on and off). **Each
step's language was reviewed adversarially** (step 1's: nothing
found, and the compiler agrees with the reviewer's own model on
1,271,555 programs, `docs/briefs/step1-review/`). Each step's runtime
was broken on purpose until every breakage was caught: step 2's found
three holes in its own tests that way, step 3's six of 70
(`docs/briefs/step3-mutations.py`), step 4's none of 50
(`step4-mutations.py`), and step 5's, which breaks the code generator
too, one of 74 and then none of 77 (`step5-mutations.py`; one more it could not see, a
`my` not made undef again on a second entry to its block, is step
6's to test with its first loop, and was); step 6's breaks the
compiler alone, the runtime having gained nothing, 46 of 49 caught the first time and three holes closed
(`step6-mutations.py`, which runs the refused tests too); step 7's
breaks the collector, the knobs and the code generator's frames, 45
of 47 caught the first time and two tests mended that did not test
what they were written for (`step7-mutations.py`); step 8's breaks the
runtime and every pass of the compiler, 77 of 81 caught the first
time, three holes closed and one breakage that nothing in the
language can see (`step8-mutations.py`); the limit of `x` is tested from C
(`runtime/tests/limit.c`), since perl can't be asked for 2^31
characters. **A fault that never happens is
invisible to a test of what prints: every fault needs a fault test of
its own, at its edge.**

**perl 5.42 was installed and everything rerun under it**:
`docs/briefs/claims.py` holds every statement these documents make
about perl as a program, 806 of them now, and all hold under 5.42.0,
run plain as the oracle runs it. [`docs/TRAPS.md`](docs/TRAPS.md)
keeps the programs, T1 to T230, by step (T119 to T124 found proposing
step 6, T132 to T142 proposing step 8, T143 to T148 by its review, T125 to T130 by the review of step 5, T131 building step 6).
**T351, found on Stevan's Mac**: a reference used as a count is its address to perl, a few billion on a Mac, so a fault test's `"a" x $r` or `1 .. $r` had perl build gigabytes there (1872 and 1874 ask for nothing now; every such test was read as if the address were 5,000,000,000). **T131 is the one to remember**: where the language faults perl may
carry on, so a loop that only the fault would end never ends under
perl; a test of that kind filled 19 GB of disk. A fault test's loop
is counted by something the fault doesn't touch, and `t/run.sh` and
`t/checks.py` now stop a program that prints past a limit. **Found at step 0**: T72 (a
line that starts `#!`, D33), T73 (`use utf8;` on a line before the
first character past ASCII), T74 (`# line N "file"` comments, step
15), T75 (`use v5.42#c`). **At step 1**: T76. **Proposing step 2**:
T77 to T82. **By the review of step 2**: T91 (a literal over 250
characters), T92 (D45), T93 (`--` on a Num, step 5). **Proposing and
building step 3**: T83 to T90 and T94 to T99, the last six each a
place where perl warns or answers with garbage that the proposal
hadn't seen (`length - 5`; `\x4 `; `substr("abcde", -8, 2)`;
`substr("abc", 0, 1e30)`, which is `ab`; `"a" x -0.5`). **By the
review of step 3**: T100 to T103; the reviewer's model and generator
are kept, `docs/briefs/step3-review/`, and the compiler agrees with
them and with perl on 54,969 of the 55,002 random statements the
model prints for, refusing the other 33 by two rules where it is the
stricter. **By the review of step 4**: T115, and nothing else new;
its search of pasts (18 million looks, by the states perl can put a
variable in) did not refute step 4's claim, the first of three to
stand. Its model is kept too, `docs/briefs/step4-review/`, and the
compiler agrees with it and perl on 36,866 of 37,103 statements,
refusing 236 where it is the stricter. T102
became D46: perl works a constant `x` out as it
compiles, so `say "before"; say "b" x 999999999999999;` prints
nothing under perl (it runs out of memory before the program starts),
where the language prints `before` and faults; a perl without the
memory for what a program asks is outside what D12 promises. No test
asks perl for a large string. What the
review of the oracle check left open is listed in `docs/TRAPS.md`,
"The checks themselves", by the step that has to close it (15: a
`dies` test that also warns; 21 and 22: files, the environment, the
clock; 16 and 19: quotes the reading rule can't pair). A test with a
sort in it breaks its ties.

**D1 to D105 are all Stevan's, and D170 to D187** (D178 the builder's defaults on step 17's review, which he confirmed, 2026-11-27, with the builder's defaults of "13b, as built" to "14, as built"; D187 his answer to D179's two open items) (D105, 2026-11-26: a sub with no signature, `sub f { ... }`, takes any number of arguments, each worked out, and sees none; `@_` stays out. Named subs are built, `sub { }` is step 14's and `method m { }` step 17's) (D104 defaults of the builder's from building step 12a, which he confirmed) (D103: `docs/DIFFERENCES.md` is kept, and `make test` holds it; its ratings are the builder's, his to move) (D102 defaults of the builder's on step 12's review, which he confirmed) (D95 defaults of the builder's at step 11a, which he confirmed) (D87 to D89 defaults of the builder's on step 10's review and its build, which he confirmed) (D81 defaults of the builder's at step 9, which he confirmed) (D73 and D74 defaults of the builder's at step 8, which he confirmed) (D57 a default of the builder's at
step 5, which he confirmed; D58 to D62 his answers to step 6, D63 to
D66 to step 7). The ones a builder meets first: the
core rule (D2); a TypeScript compiler emitting C (D3); a fault can't
be caught (D13); perl's warnings are faults (D15); loop variables are
read-only and containers freeze (D17); a sub can't see its context
(D18); `class`, and `package` only as a namespace (D19); brackets on
a program's own calls (D21); a number is integral or it isn't (D35),
and a value has no past (D36, D40, D45); the name (D32). perigrin has
agreed to the probe corpus (D11). **The review of step 5 found seven kinds of program
the compiler took and should not have** (T125 to T130, and more of
T112), all refused or faulted now: `$t .= ($u = $x . $z)`, where
perl 5.42 itself never assigns `$u` (the one that printed what perl
doesn't; D57); `++` or `--` on a Num of 2^53 or more, where perl
warns by where the Num is and not by whether the step is lost; a
tested `=` that perl folds to a constant, `$x = 0 && $y`; the
file-handle guess after `substr(` and `index(`; a name past 251
characters; `$x =- $y`; `say ("a")` with its `if` on the next line.
Its model is kept, `docs/briefs/step5-review/`, with the drivers
that hold the compiler to it and to perl (`compiler.py`,
`spacing.py`, `handles.py`, `shapes.py`). **Step 5's claim, that a
variable's past shows nowhere the language doesn't fault, stood**:
10,000 pairs of programs and 223,000 singles, nothing but the Num at
2^53. The builder's own evidence
(`docs/briefs/step5-increments.py`) had missed that one for want of
a value, and has it now. **Step 7's adversarial review** (`docs/briefs/step7-review/`, with a
prototype of the design) could not break its rule, and corrected the
proposal round it: poison must check wherever a string is read and
again after an allocation; the cap must count the poisoned dead; ten
holes in the test plan, each closed. Stevan's Mac ran `make test`
green after step 6 and again after step 7, and the tests and the
sanitizers green after step 11a (2026-11-26). **Step 9, arrays and
lists, is built** (2026-11-25; D76 to D81; `docs/PLAN.md` has the
build's own account, and `docs/LANGUAGE.md`, "Arrays and lists", the
language). **An array**, `my @a`, is a variable of its own name (`@x`
and `$x` are two): `$a[I]`, `$#a`, `scalar(@a)`, and the count
wherever one value is wanted; a read past either end is undef and
makes nothing, a store past the end makes the array longer, one
before the start is a fault. **A list** is values copied as it is
built, and flattens: `(...)`, a range, `(LIST) x N`, the slices
`@a[...]` and `(LIST)[...]`; `say` and `print` take one; an array
among a call's arguments flattens, so a sub is handed a count and a
pointer to each argument and faults for a wrong count itself. **A
list assignment is a statement** (D78): `my ($x, @rest) = ...`,
`($x, $y) = ($y, $x)`, `@a = LIST`. `push`, `pop`, `shift`,
`unshift`, `splice`. A sub that returns nothing is no value in a
list (D79). **D76: a later part of an expression or a list may not
change what an earlier part names** (an element, a slice, an array,
`$#a`, a scalar that is an item of a list), refused by one walk over
the whole program, `checkOrder`. **The orders are perl's** (D80):
`$a[I] = V` is V, then I, then the store; `$a[I] OP= V` and a step
are I, the target made, then V; a list assignment is its right side,
every target's index, then the stores; a list slice its indexes
first. **`for my $x (LIST)`, spelled `foreach` too** (9b): the list
is copied once, `$x` is a copy, new each time round and read-only; a
range alone is counted in C and builds nothing; **every array named
anywhere in the list is frozen while the loop runs**, a count on the
array, given back on every way out (the end, `last`, a jump to a
loop further out, `return`), and a store to it or a change of its
size, from the block or a sub it calls, is the fault `an array was
changed while a foreach is over it`. `$#a` names `@a`: the loop that
changes an array as it goes takes the count into a `my` first.
**D77**: a loop is refused when its block, or a sub the block calls,
can change a scalar named anywhere in its list, a range's end too
(T172; D81 says the exception is sound and not made). An element or
a slice past either end in a loop's list is a fault, through every
shape perl would make it by (T161, T169), and so is a slice in a
call's arguments, and a counted range within 512 of the smallest
integer (T166). **In the runtime** an array is a block of the
collector's with storage of its own (`realloc`, counted against the
cap, starting no collection), a list is an array in a temporary, and
a loop's list has a slot of its own, a declaration no program can
name. **Tests**: 410 to 417 and 420 to 439 from `t/models/list.py`,
450 to 453 by hand, 460 to 494 refusals (9a); 811 to 813 and 820 to
854 from `t/models/each.py`, 814 by hand, 855 to 859, 881 and 882
faults by hand, 860 to 880 and 883 to 885 refusals (9b); 691 golden
tests and 124 unit tests in all. **Broken on purpose**: 9a's 66 of
69 caught the first time, two holes closed by 453 and one test the
script had not been running; 9b's 55 all caught when it ran, five tests having been added while the list of breakages was written, for what it showed nothing would catch. **T131 came back**: a
fault test that pushes onto the array its loop is over never ends
under perl, so every change in such a loop is followed by `last`.
**Refused until step 10**: `return` of a list, `@rest` in a
signature, `for (LIST)` and the `for` modifier (both `$_`), a slice
on the left of `=`, `$#a = N`, `@a` in a string. **Step 9's
proposal** was reviewed adversarially before it was built: eleven
ways to be WRONG (T157 to T168, `briefs/step9-review/`), which is
where "named anywhere" and the written orders come from. **Next:
step 10**, list operators, `$_` and list returns: **proposed and agreed** (2026-11-25, `docs/PLAN.md`; D82 to D86, each the recommendation: perl's merge ported for `sort`, with the licence of `pp_sort.c` to account for when the repository gets one (D82); the generated code drives the sort and the runtime never calls a block (D83); `grep` and `map` are a count where one value is wanted (D84); a block always, and `$_` always written (D85); three sub-steps, 10a list returns, 10b `$_`, 10c `sort` (D86). T173 to T184 were found writing it, with 46 statements about perl). **Its adversarial review found six ways to be WRONG** (T185 to T192, `briefs/step10-review/`; the proposal is amended at its end, "What the review found", and D87 has the builder's defaults on it, for Stevan to confirm): `grep`, `sort` and `reverse` hand on the containers they were given, so they name what their list names for D76's walk, and `join`'s separator is the first item of its list; perl's in-place `@a = sort BLOCK @a` drops elements that were never stored, so an undef there is a fault; a `sort` with a block makes elements past the end, so D80's fault holds in its list; a word that is not perl's own first after `sort` is a comparator's name or a string to perl, and is refused; `map`, `grep` and `sort` take no brackets of their own. What stood: the numeric past (108,416 comparisons, every difference already a fault) and the blocks perl throws away (21,600 sorts). **10a is built** (2026-11-25; `docs/PLAN.md` has the account, `docs/LANGUAGE.md` the language under "A sub that gives back a list" and "join and reverse"): `return LIST;` and a list as a last statement, every value to a call where a list is wanted; **D18's fault**, `f returned a list where one value is wanted`, for a `return` that is list-shaped by how it is written, raised by the `return` before anything of it is worked out; `sub f($x, @rest)`, a copy, filled at its turn; `join(SEP, LIST)` and `reverse(LIST)`, with brackets or without, `reverse` refused where one value is wanted. **Which subs give a list is known as the program compiles** (`shapes.ts`: a list-shaped `return` or last statement, or a call of such a sub handed on), and decides whether a call's arguments are handed over as places, read late, or built as one list; a sub is handed its arguments' count, their places, and, when they were built as a list, where that list's values are. Tests: 1000 to 1002 and 1010 to 1047 from `t/models/ret.py`, 1003 by hand, 1048 and 1049 faults by hand, 1050 to 1071 refusals; 760 golden tests and 125 unit tests in all. Broken on purpose: 51 of 56 caught the first time. Three were holes, each a way of being list-shaped that no test reached (brackets and a comma round an array, a slice of an array by one bracketed index, the second arm of a `? :` alone), and 1072 to 1074 close them; one breakage was the builder's own mistake and changed nothing; and one nothing in the language can see: whether `join` reads its separator before or after its list is built, since D87 refuses a list that could change it. **10b is built** (2026-11-25; `docs/LANGUAGE.md`, "`$_`, map and grep"): `for (LIST) { }` and `STATEMENT for LIST;`, which are 9b's `foreach` with `$_` for its variable; `map { } LIST` and `grep { } LIST`, a `foreach` in the middle of a statement, the block generated where it stands and its value added to the list being built, so that **nothing calls anything and the runtime gained nothing**. `$_` is read-only, a declaration of its binder's seen in the block alone (not in a sub the block calls), always written (D85), never declared by a program. The list is copied, its arrays frozen, D77 for its scalars, T177's fault past the end; `grep` names what its list names for D76 and `map` nothing; where one value is wanted both are a count (D84); list-shaped after `return`. In a block: no `return`, no `last` or `next` to a loop outside it, an expression last (or a `say`, worth `true`), a word operator allowed there, and not a string or a number and a comma first, nor `{`, nor empty (T175). A block's statements have their temporaries after those of the statement it stands in, and what that statement declares has its slot after the block's. **perl 5.42 itself crashes on a `grep` whose block shifts its array** (T194): no test asks it to. Tests: 1100 to 1102 and 1110 to 1154 from `t/models/it.py`, 1103 by hand, 1155 and 1156 faults by hand, 1160 to 1195 refusals; 847 golden tests and 127 unit tests in all. Broken on purpose, the compiler alone: 37 of 41 caught the first time; one hole closed, one test mended, and a bug found by it: a `for`'s header with a block in it was read as three parts for the block's semicolon. **10c is built, and step 10 with it** (2026-11-26; `docs/LANGUAGE.md`, "sort"): `sort LIST`, by string, and `sort { } LIST`, with `$a` and `$b`, read-only and the block's alone. **Every comparison is perl's, in perl's order** (D82): `runtime/sort.c` is `pp_sort.c`'s merge (natural runs, then a binary merge), ported statement for statement, and `t/models/merge.py` the same in Python; each asks for exactly the pairs perl hands a block over 4,200 lists, one way of comparing among them being no order at all. So a block that counts, prints or is inconsistent shows what it shows under perl. **The generated code drives the sort** (D83): `rt_sort_next` runs the merge to its next comparison and returns the two values, the block is generated where it stands, `rt_sort_answer` takes its value, and `rt_sort_next` takes up where it was (the merge's variables in a struct, a `switch` on which comparison it stopped at). **The runtime still calls no generated code**, and what D68 kept open for step 29 is open. **`runtime/sort.c` is perl's code ported, under perl's terms, in a file of its own that says so: its licence is to be settled when the repository gets one** (D82, Stevan's note). The block's value is a whole number, a fault outside 32 bits; the list is copied, its arrays frozen, D77, a fault past the end; a `sort` names what its list names; refused where one value is wanted; an undef in `@a = sort { } @a` is a fault (perl sorts in place and drops what was never stored); a word or a scalar first after `sort` is refused, and so are brackets of its own; a lone value is looked at for the four blocks perl throws away. Tests: 1200 and 1201 (the comparisons, logged) and 1210 to 1235 from `t/models/sort.py`, 1202 by hand, 1236 and 1237 faults by hand, 1250 to 1269 refusals; 898 golden tests and 129 unit tests in all. Broken on purpose: 40 of 40 caught, fifteen of them breakages of the merge itself; one, the single value picked up into a long run, was caught only by the runtime's own test of the machine, so 1201 has three lists that take that path, and the golden tests catch it too. **Next: step 11a, interpolation, pulled forward from step 16 to before the census (D90, Stevan's, 2026-11-26), and then 11b, the census.** **11a is built** (2026-11-26; D91 to D94 are Stevan's answers, each the recommendation, and D95 the builder's defaults, which he confirmed; `docs/PLAN.md`, step 11a, has the proposal, its review and the build's account, and `docs/LANGUAGE.md`, "A variable in a string", the language; T196 to T212; 55 rows of `claims.py`, 737 in all). **In double quotes**: `"$x"`, `"${x}"`, `"@a"`, `"@{a}"`, `"$a[I]"`, `"@a[I, J .. K]"`, `"$#a"`, `"$#{a}"`, where **I is a whole number or a scalar variable** (D91; no leading zero, at most 2^63 - 1). An array's values are joined with one space. **Every other `$` or `@` in double quotes is refused** (D92), and so is what perl would take into a variable hard after it: `::`, `{`, a second `[`, `->` before `[ { @ $`, a character past ASCII after a bare name; after braces nothing is. Each piece is made a string as `.` makes one, an undef is D48's fault, of two faults the left one's. **The lexer does it**: a string with a variable in it is a `str` token with `pieces`; the tree's node is `interp`, which the checker's walks do not look inside; the generated C is `rt_concat` and `rt_join`, and **the runtime gained nothing**. Tests: 1300 to 1302 and 1310 to 1346 from `t/models/interp.py`, 1303 and 1349 by hand, 1350 to 1450 refusals from a table by hand (`briefs/step11a-refusals.py`); 1,041 golden tests and 131 unit tests in all. The compiler agrees with the reviewer's model on the pieces of all 805,000 strings both take, of 1,885,000 (`briefs/step11a-review/compiler.py`). Broken on purpose: 62 of 66 caught the first time, four holes closed. What perl showed: **an interpolated string is a value, made where it stands** (T196: `"$x-" . ($x = 5)` is `3-5`), so it is no piece of a row of dots and names nothing; the risk is where a name ends (`"a $ b"` is `$b`, `"$x::y"` runs, `"$#a::"` is `-1` in silence, `"@-"` and `"@_"` are silent), so a `$` or `@` begins one of a short list of shapes or is refused; and perl loses the assignment in `$t .= ($u = "$x$z")` (T198). **Its adversarial review** (`briefs/step11a-review/`, with a model of the lexing rule held to perl over 890,000 strings) found one way to be WRONG, a leading zero in an index, which is octal to perl (T211), and overturned no recommendation. **The census's first run, before 11b is proposed, found a WRONG** (T213, 2026-11-26): of 5,786 distinct probes run once beside perl by a throwaway script, eleven printed what perl does not, all one trap, step 9's: an assignment to an element, and `++$a[0]`, are the element itself to perl, read late (`($a[0] = 5) + ($a[0] = 7)` is 14), and D76's walk had not counted them as naming their array. They do now, and each is refused (1451 to 1458; `checker.ts`, `named`). The rest of that run: 4,990 refused, 718 the same as perl, 67 a fault where perl prints on. **11b, the census, is built** (2026-11-26; D96 and D97, Stevan's; `docs/PLAN.md` has the proposal and the account). **`t/census/`**: 5,786 probes from perl5-son, Chalk and pvm's `conformance/mdtest`, `use v5.42;` in front of each (`import.py`, `SOURCES.tsv`): `run/`, the 2,947 that are compiled and run; `by-design/`, the 2,633 the language refuses for good, each with its decision in `BY-DESIGN.tsv`, never run, and moved back by hand if the language takes back what refuses one; `not-perl/`, the 206 perl itself stops at. **`make census`** (`t/census.py`, two minutes; not part of `make test`) writes **`t/census/census.json`**, one probe a line, kept in git: **718 SAME, 66 LOUD, 2,163 REFUSED (1,662 for a later step, 501 open), no WARNS, none UNJUDGED, no WRONG.** The verdicts and their rules are at the head of `t/census.py`; a refusal's reason comes from a table there, by the compiler's message, and **a step that takes a construct in takes its row out, and says how the census moved**. `make test` runs no probe: it holds the file to `run/`, to no WRONG, and to the last commit's SAME (a probe leaves SAME by a decision, named in `t/census/LEFT-SAME.tsv`), and runs the census's own 33 tests. **A WRONG the census finds is committed, red, and fixed before the step ends**, with a golden test and a row of `TRAPS.md`. PerlOnJava's suite, which pvm carries, is for step 18. **Step 12, hashes, was proposed and agreed** (2026-11-26, `docs/PLAN.md`; T214 to T222; D98 to D101, each the recommendation: two sub-steps, 12a the hash itself and 12b what stands on it; in a string a key is a word or a scalar variable; a slice, an array's or a hash's, may stand on the left of a list assignment; no `each` and no loop of two variables). **Its adversarial review found two ways to be WRONG** (`briefs/step12-review/`; T223 to T229; D102, the builder's defaults on it, which Stevan confirmed): a word alone in braces, and a word before `=>`, is a string only on one line (`$h{` and `true` on the next line is the key `1` to perl; `v65` and `=>` on the next is the key `A`), so both are refused across a line; `keys` and `values` are named unary operators too; an odd count for a `%` parameter is a fault as the sub is entered; `delete` and an assignment to a hash are changes for D76. **12a is built** (2026-11-26; `docs/PLAN.md`, "12a, as built", has the account, and `docs/LANGUAGE.md`, "Hashes", the language; D104 has the builder's defaults, which Stevan confirmed). **A hash**, `my %h`, is a variable of its own name (`%x`, `@x` and `$x` are three): `my %h = LIST;` and `%h = LIST;`, keys and values by turns, a key given twice keeping its first place and its last value, **an odd number of values a fault**; `$h{KEY}`, where **one word alone in the braces is that string, whatever the word**, and anything else an expression made a string as `.` makes one (so `1`, `1.0` and `"1"` are one key; an undef key is D48's fault, a whole Num from 10^15 D36's); a read of a key that is not there is undef and makes nothing, a store makes it, and every assigning operator and `++` work on an element as on an array's, by D80's orders; **`=>`** is a comma that makes a string of the word before it; `exists $h{k}` and `delete $h{k}`; `keys %h` and `values %h`; `%h` where a list is wanted is its keys and values by turns, and **where one value is wanted `%h`, `keys %h` and `values %h` are how many keys there are**. **A hash keeps its keys in the order they were first stored** (D27): the one place a program may print what perl does not, so a test that asks perl sorts. **Refused**: a word in braces or before `=>` that is not on one line with them (T223, T224); `-word` in either place; `$h{}`, `$h{a}{b}`, a comma in a key, a blank before the brace; `exists`, `delete`, `keys` or `values` without brackets before an operator that binds tighter than a comparison (T220, T225), or of an array; any of them but `delete` alone as a statement; `%h OP= ...`, a hash that is not the last target, an assignment to one as a value; `length(%h)`, `defined(%h)`, `%h{...}`, `each`, `%_`; `map { $_ => 1 } @l`, for the comma in its block (`map { ($_ => 1) } @l` says it); and by D76 a later part of an expression or a list that changes a hash an earlier part names, where an element, `values` and the hash name it, `keys` does not, and a store, a `delete` and an assignment to the hash are changes. **Refused until 12b was built** (D104): a hash in the list of a `for`, a `map`, a `grep` or a `sort`, other than by `keys` (`for my $k (sort keys %h)` is in; `for my $v (values %h)` and `sort values %h` wait for the freeze), a slice `@h{...}`, a `%opts` parameter, and `"$h{k}"`. **In the compiler** a hash, its `my` and its element are the array's nodes with a flag (`hash`), so every walk the checker has, D76's and D80's orders with them, is an array's; `hashop` is the one new node (`exists`, `delete`, `keys`, `values`, and `count`, which is `scalar(%h)`); the lexer makes the strings of words, has `=>` as a comma whose text is `=>`, and marks the braces of a key (`subscript`), so that the brace that closes one ends a value. **In the runtime** (`runtime/hash.c`) a hash is the block an array is, with another tag: its storage holds a key and its value by turns in the order stored, so the collector and the cap treat it as they do an array, and over it is an index by the key's bytes (no seed); a deleted pair is a hole, closed when the index fills or more than half the pairs are holes; a key that was a number is made a string as it is stored, the one allocation. **An array's own block is three words longer for it**, 88 bytes empty. The runtime already faults a change to a frozen hash, tested from C, for 12b. **Tests**: 1500 to 1502 and 1510 to 1530 from `t/models/hash.py` (a hash is a Python dict), **1503 from the model too, a `new` test, the first there is: D27's order, where perl has no answer**; 1540 and 1541 by hand with perl's answers, 1542 the order by hand, 1550 to 1606 refusals from a table by hand (`briefs/step12a-refusals.py`); 1,141 golden tests and 142 unit tests in all; 795 statements about perl. **The oracle check's reading rule was mended first** (the review's findings, each with a fixture in `t/checks/`), and learned three more places a hash is only counted; it is still by pattern, and a list of `keys` that is only counted later sorts or goes in a `new` test. **Broken on purpose** (`briefs/step12a-mutations.py`): 79 of 84 caught the first time; five holes in the tests closed; **and it found T230, a WRONG since step 9**: `$a[$i = 2] = $i . "v";` stores `2v` under perl, which joins a concatenation as it stores it, after the index is worked out, and the compiler printed `0v` (an interpolated string too, since 11a). Refused now, D57's kin: the index or key of an element stored to may not change a variable that a concatenation on the right reads, itself or through a sub (1607 to 1611). The sanitizers found a hash's index not freed as the program ends. Green under gcc, clang, and UBSan with ASan. **The census** (`make census`, rerun): of the 638 probes that waited for step 12, 91 are SAME now, 181 wait for 12b, 127 for references, 163 are refused by design behind their hashes and moved to `by-design/` (2,796 there now), 70 are open; **809 SAME, 67 LOUD, 1,908 REFUSED (1,367 for a later step, 541 open) of 2,784 run, no WRONG**, and no probe left SAME. **What the build found**: `sort(keys %h)` is refused, by step 10c's rule that `sort` takes no brackets of its own, and it is what a Perl programmer writes: one for the reading of the census's open refusals. **12b is built, and step 12 with it** (2026-11-26; `docs/PLAN.md`, "12b, as built"; `docs/LANGUAGE.md`, "A loop over a hash", "Slices", "A hash as the last parameter", "A hash's element in a string"). **A hash in the list of a `for`, a `map`, a `grep` or a `sort` is frozen while it runs** when it is there by `values`, by itself, by a slice or by an element (D17, T217): the block may read it, and a store, a new key, a `delete` or an assignment, from the block or a sub it calls, is the fault `a hash was changed while a foreach is over it`; **not by `keys`**, which are copies, nor by a count, nor in a string; `1 .. %h` names the hash and freezes it, as `$#a` does its array. An element or a slice there whose key is not there is a fault (T216), and so is such a slice among a call's arguments. **A slice**, `@h{K1, K2}`: the values in the order asked, undef for a key that is not there, nothing made; refused by one key and where one value is wanted. **On the left**, `@h{...} = LIST;` and `@a[...] = LIST;` (D100): the right side, every key or index, then the stores, an undef for each target the list does not reach (T228); **the one target of its assignment, for now** (Stevan's: `($x, @h{...}) = ...` is refused), and `OP=` is refused. `delete @h{...}` gives a list. **`sub f($x, %opts)`** and `%` alone: the last parameter, a copy, no default; **an odd number of arguments left for it is a fault as the sub is entered**, before any default (T226). **In a string** `"$h{word}"` and `"$h{$k}"`, the key a word or a scalar variable hard against its braces (D99), every other key refused; after it `[`, `{` and `->` before `[ { @ $` are refused and the rest is text (T227); `"@h{...}"` is refused. **In the compiler** the resolver puts a hash in the set a loop freezes; a hash's slice is the `slice` node with the `hash` flag; a slice on the left is the one target of a `listassign`; `hashop` has `keys` for a `delete` of a slice; a parameter has `hash`; the lexer's string piece is `helem`. The runtime gained seven small functions (`runtime/hash.c`, and `rt_slice_store`). **Tests**: 1620 and 1622 to 1624 and the faults 1640 to 1707 from `t/models/hash.py`, 1621 a `new` test (the loops with no sort); 1710 by hand; 1720 to 1761 refusals from a table by hand (`briefs/step12b-refusals.py`); 1,253 golden tests and 146 unit tests in all, 806 statements about perl. **The oracle's reading rule learned** an array filled from a hash that is only sorted or counted, a loop or a `map` over a hash whose block never reads what it is handed, and a hash handed to a sub whose last parameter is a hash, each with fixtures both ways (55 in `t/checks/`). **A fault test of the freeze reads nothing it is handed, and sorts under a `grep` or a `sort`**: perl's order would show. **Broken on purpose** (`briefs/step12b-mutations.py`): 49 of 54 caught the first time, two holes closed, three breakages that were the script's own mistakes. **The census**: of the 181 probes that waited for 12b, 83 are SAME now, 58 refused by design, 22 wait for step 16; with D105 (a sub with no signature, another session's, merged here) it stands at **1,019 SAME, 124 LOUD, 2,120 REFUSED (1,233 for a later step, 887 open), 1 UNJUDGED, of 3,264 run, no WRONG**. Green under gcc, clang, and UBSan with ASan on the merged tree. **Next: step 13, references and nested data**: proposed, decided (D106 to D114) and reviewed since, and 13a built (below). **What step 12 leaves for whoever takes 13**: nothing of 12 is unfinished or uncommitted. Stevan's Mac ran `make test`, `make sanitize` and `make census` green on the tree with step 14 (2026-11-27), 12b in it. Three refusals that are stricter than they have to be, each recorded and none decided against: `sort(keys %h)` (step 10c's rule that `sort` takes no brackets), `($x, @h{...}) = ...` (a slice is the one target of its assignment, for now: D100's note), and T230's rule, which refuses `$h{$i = "b"} = "$h{$i}!"` though perl reads that piece early. The oracle's reading rule for hashes is the part of the checking to trust least: it is by pattern, it was widened five times in step 12, each time with a fixture it must pass and one it must fail, and the eight seeds are what stands behind it. A `new` test (1503, 1542, 1621) is checked by nothing but its model or a hand. The census has 887 open refusals that nobody has read. Step 13 will meet `$h{a}{b}`, `"$h{a}{b}"`, `%$r` and `@{[ ... ]}`, each refused today with step 13 in its message, and 127 of the probes that waited for hashes now wait for it. **No fault test asks perl for what crashes it** (T194's kin: a `grep` or a `sort` over `values` whose block deletes). **`docs/DIFFERENCES.md` is part of the process** (D103, from another session the same day): a step that adds a decision or takes a construct in moves its rows, and `t/checks.py differences`, part of `make test`, fails until it has. Open with the repository's licence: `runtime/sort.c` (D82) and the census's probes. **Step 13, references, was proposed and decided** (2026-11-26 and 27; `docs/PLAN.md`, step 13; D106 to D113, each the recommendation under Stevan's "do not ask me questions", and D114 for its adversarial review; T231 to T256; four sub-steps, 13a elements, 13b the whole container, 13c `\$x`, 13d in a string). **13a is built** (2026-11-27; `docs/PLAN.md`, "13a, as built", has the account, the builder's defaults and what 13b to 13d need; `docs/LANGUAGE.md`, "References", the language). **A reference** is a value that says where an array or a hash is: `[ LIST ]` and `{ LIST }` make a new one (an odd list for `{ }` is a fault), `\@a` and `\%h` are the variable's own. **`EXPR->[I]` and `EXPR->{K}`** are elements through one, the arrow left out between two subscripts (`$a[0][1]`, `$h{a}{b}`, `$r->[0]{k}`), after a scalar variable, an element, a call, `[ ]`, `{ }` or brackets round one value. **Reading through undef or what is not there is a fault** (D107), `undef where a reference is wanted`, and through anything else `not a reference to an array` (or `to a hash`), where perl makes the container as it reads; `exists` and `delete` read their chain. **Storing makes every hop**, as perl does (T248), with `=`, every assigning operator, `++` and `--`, and as a target of a list assignment: only a variable or an element is made, and not a loop's variable, `$_`, `$a` or `$b` (D114, T250, T252); a parameter is, in its copy. **A reference is true, defined, `==` and `!=` to another by identity, and a fault wherever else a number or a string is wanted** (D112): `a reference where a number is wanted`, `... a string ...`, at every operator and builtin, each with a fault test. `ref` gives `ARRAY`, `HASH` or the empty string; `ref $r . "x"` is refused. Copies are shallow; a cycle is collected. **`{` where a value may begin is a hash, where a statement may a block** (D113): the lexer says which, by the token before; `{` first after `say` or `print` or in their brackets, and a block that begins with a word, a string or a number and a comma, are refused. **Every walk over names has one more, "what references reach"** (D109; `REACH` in checker.ts): a read through a reference names it and the head of its chain, a store through one changes it and the head (making a hop assigns it, T249), an array or hash with a `\` anywhere is named and changed under both, and a sub changes it if anything it calls does; D76, D77, D57, D69 and T230's rule all use it. Making is held to what the right side *is* (`aliases`): `$a[0][0] = $a[0]` is refused and `$m[$i][$j] = $m[$i - 1][$j]` is in. **An element through a reference in the list of a `for`, a `map`, a `grep` or a `sort` freezes every container on its way** (T251), kept in a second hidden declaration of the binder's, `the frozen`. **Cut by D108**: `@$r`, `%$r`, `$$r`, `$$r[0]`, `$#$r`, a subscript after braces; by D110: `\` before an element, a slice, a list or a value. **Refused until their sub-steps**, each message naming it: `->@*`, `->%*`, `->$#*`, `@{ }`, `%{ }`, `$#{ }`, slices through a reference (13b); `\$x`, `->$*`, `${ }` (13c); anything of a reference in a string (13d). **In the compiler** the nodes are `chain` (`head`, `index`, `hash`), `anon`, `ref`, and `hashop` with a `chain`; `genChain` in codegen.ts works a chain out to its last container, reading through or making. **In the runtime** (`runtime/ref.c`) a reference is `RT_TAG_AREF` or `RT_TAG_HREF` with the container's block for its payload, `rt_deref` gives the container back as an array's or a hash's variable holds it, `rt_vivify`, `rt_elem_hop` and `rt_helem_hop` make, and **the collector walks from a container to what it holds with a stack of its own** (`marks`, in the context), so a list linked a million deep uses none of C's. **Tests**: 1810 to 1814 and the faults 1820 to 1909 from `t/models/ref.py` (Python's lists and dicts are the references); 1910 to 1982, 1986 and 1987 refusals from a table by hand (`briefs/step13a-refusals.py`); 1983 a chain a million deep under the stress knob, 1984 cycles under a cap of 8 MB; 1985 by hand; four more unit tests in C (`runtime/tests/ref.c`). 474, 1557 and 1558 are faults now and 1559 a `same` test; the refusals of 11a and 12 that named step 13 name 13b to 13d. **1,435 golden tests, 151 unit tests, 885 statements about perl.** **Broken on purpose** (`briefs/step13a-mutations.py`): 61 of 69 caught the first time, seven holes closed (1985 to 1987), one breakage that changed nothing. **Found building it**: T258 (perl crashes on a `map` whose block replaces what its list reads through), T259 (perl assigns `$t .= ($r->[0] = $x . $z)`: T129 is a variable's alone), T340. **And T257, found by step 14's review, a WRONG since step 9**: a sub that ends in an assignment of a list gave undef where perl gives the count of its right side; it is the fault for a sub with no value now, as D78 says (1800 to 1808). **The census** (`make census`, rerun, and sorted): of the 795 probes that waited for step 13, 51 are SAME, 32 LOUD, 233 refused by design (175 for D108) and moved to `by-design/` with 68 more that had been open, and the rest wait for 13b (36), 13c (30), 13d (76), 14 (172), 17 (113) or are open (38); **1,070 SAME, 157 LOUD, 1,732 REFUSED (954 for a later step, 778 open), 4 UNJUDGED, of 2,963 run, 2,617 by design, no WRONG**, and no probe left SAME. Green under gcc, clang, and UBSan with ASan. **13b is built since** (its paragraph follows 16's). **What 13a left for whoever took 13b**: the builder's defaults in "13a, as built" are Stevan's to overturn, none is a decision; D109's refusals met 14 probes, all order-hunters, and whether they bite real code is not known; the freeze of a chain anywhere in a binder's list is wider than perl's aliasing (a chain inside an index freezes too), as an array named anywhere is; three refusals stricter than perl that a Perl programmer will meet: a blank between subscripts, `(LIST)[0][1]`, and `exists` or `delete` through a chain that starts from a call. Stevan's Mac ran `make test`, `make sanitize` and `make census` green on the tree with step 14 (2026-11-27), 13a in it.
**Step 15, `die`, `try`, `catch`, is built and merged** (2026-11-27, built in a tree of its own beside 13a and 16 from 151ae11, merged after 13a; D140 to D151, the builder's recommendations under Stevan's standing instruction; `docs/PLAN.md`, step 15, has the proposal, its review, "15, as built" and "15 merged with 13a"; `docs/LANGUAGE.md`, "die, try and catch"; T300 to T320). **`die LIST`** makes perl's message byte for byte (joined with nothing, `Died` when empty, ` at FILE line N.` unless it ends in a newline) and throws it; uncaught, stderr after stdout and exit 255, a `dies` test. A list operator and a value anywhere but tested or first (D146); `$x or die ...;` is refused as D56 refuses every statement joined by a word operator. **`try BLOCK catch ($e) BLOCK`**, a statement; `return`, `last` and `next` in either do what they do anywhere; **a fault is never caught** (D13); a sub that ends in a `try` has no value. `...` is `die "Unimplemented"` (D145); `finally` and `defer` refused until step 21 (D144); a `# line N` comment refused (D147). **The review found three WRONGs**: perl's line for a statement over several lines and for a `while`'s test is its own (T316, T317), so a `die` or `warn` not written to end in a newline is refused there (D150); perl exits with `$!` after a string read as a number or a `**` underflowed (T319), so an uncaught `die` after one faults (D151). **15b**: `warn LIST` (`true`), `say STDERR` and `print STDERR`; **`t/run.sh` keeps stdout and stderr apart, stdout first**, a test that writes to stderr and ends normally is of kind **`warns`** (D149), and for `dies` and `warns` the oracle reruns perl with `t/oracle/Warned.pm`, which marks every warning not the program's own. **In the runtime** (`runtime/unwind.c`) a `try` is `setjmp` and a `die` `longjmp` (D141): the `try` notes the frames, the depth, the sorts and the freezes held (a stack in the context now, kept by `rt_freeze` and `rt_thaw`, which 13a's `rt_freeze_all` goes through), the thrown value goes through the context, and the generated code's list of what every way out does (`open`) closes a `try`. **At the merge, D142's reference**: one value that is a reference is thrown as itself and a `catch` gets the container; uncaught, among several values or in a `warn`, D112's fault, where perl writes an address. Tests: 3000 to 3004 by hand, 3010 to 3016 from `t/models/die.py`, 3050 to 3065 `dies`, 3080 to 3095 faults, 3100 to 3148 refusals (`briefs/step15-refusals.py`; 3145's message is 13a's D113 since the merge), 3200 to 3203 `warns`, `runtime/tests/unwind.c`; and from the merge 3800 to 3810 (a reference thrown and caught, stores through references in a `try`, D112 in `die` and `warn`, the freeze and D107 not caught, D109 seeing a store in a sub's `try` or `catch`). Broken on purpose (`briefs/step15-mutations.py`): 52 of 58 caught the first time, five holes closed. The census, after the merge: 17 probes that waited for 15 use `eval` (D20) and moved to `by-design/`, one with `# line` (D147); **1,072 SAME, 157 LOUD, 1,712 REFUSED, 4 UNJUDGED, of 2,945 run, 2,635 by design, no WRONG**, no probe left SAME. 1,543 golden tests, 154 unit tests, 968 statements about perl. **The oracle check was slow** (about 12 minutes, `make test` 13): it compiled every `fault` test serially, and each compile rebuilt the runtime at `-O1`. Since D10's commit after the merges the driver links a runtime built once when `CURLY_RT_OBJ` names one (`t/run.sh`, `t/checks.py` and `t/census.py` set it, each removing it at its end), the oracle runs its tests in a pool, and `rt.test.ts` builds each C program once: `make test` takes about six minutes on the cloud machine's four cores, the unit tests 16 seconds of it (they were four minutes).
**Step 16, strings the rest, is built and merged** (2026-11-27, built in a worktree of its own from 151ae11 beside 13a and 15, merged after both; D120 to D131, each the recommendation by Stevan's standing instruction; `docs/PLAN.md`, step 16, has the proposal, its review, "16, as built" and "16 merged with 13a and 15"; `docs/LANGUAGE.md`, "q, qq, qw and heredocs", "ucfirst, lcfirst and rindex", "chomp and chop", "sprintf and printf"; T260 to T284; `briefs/claims16.py`, which `claims.py` reads). **16a**: `q`, `qq` and `qw` with one of the four brackets hard against the word, the string ending where perl's ends; `qq` is double quotes whole, but a backslash before its own bracket is refused (T278); **`qw` is a token the parser reads as a bracketed list** (T260: `qw(a b)[1]` is a slice, `for my $x qw(a b)` refused as perl refuses it); heredocs `<<"END"`, `<<END`, `<<'END'`, each with `~`, one on a line, nothing on that line going past its end (T264), `'END'` keeping every backslash (T262), `~` refusing a line that does not begin with the terminator's blanks (T263). The lexer does it with `closing`, `body`, `quoteLike` and `hereDoc`, calling 11a's `escape` and `variable`, so a chain in `qq` or a heredoc is refused for 13d as in double quotes. **16b**: `sprintf(FORMAT, LIST)`, a value as `join` is, and `printf(FORMAT, LIST);`, a statement as `print` is; **the format is a string literal with no variable in it** (D124, T22), read by `compiler/src/format.ts`; fifteen conversions, five flags, widths, precisions and stars (D125); **the count is checked, a fault both ways** (D126); a value past what perl converts exactly, a negative zero, Num or string, to `%e %f %g` (T267, T282), undef: faults (D127). `runtime/format.c` counts and then writes, one allocation; integers by hand (macOS has no `%b`), floats through `snprintf` but a bare `%.0f`, which is perl's own `F0convert` (T280). **16c**: `ucfirst`, `lcfirst` (named unary, a first character past ASCII a fault), `rindex` (perl adds the piece's length to the position before clamping, T281), and **`chomp` and `chop` as statements on one scalar variable**, the variable assigned what `rt_chomp`/`rt_chop` make of it, so they are no value anywhere (D130); `chomp` leaves a number (T279) and, since the merge, a reference, as perl does; `chop` makes the string. `runtime/strfn.c`. **A reference anywhere 16 takes a string or a number** is D112's fault (3820 to 3837, from the merge). **The review** (`briefs/step16-review/`) found five ways to be WRONG, each answered in D131. Tests: 2600 to 2603 from `t/models/quote.py`, 2620 to 2656 refusals (`briefs/step16a-refusals.py`); 2700 to 2703 from `t/models/fmt.py`, 2720 to 2746 faults and 2760 to 2790 refusals (`briefs/step16b-tests.py`), the 2^31 limit from C (`runtime/tests/format.c`); 2800 and 2801 from `t/models/strfn.py`, 2820 to 2828 faults and 2840 to 2854 refusals (`briefs/step16c-tests.py`). Broken on purpose (`briefs/step16-mutations.py`): 77 of 83 caught the first time, three holes closed, three breakages nothing can see. **Left as 16d** (D120): the case escapes, `substr` of four arguments, `reverse` of a string where one value is wanted, `__FILE__`/`__LINE__`, POD, `printf` to a handle (21), `uc`/`lc` past ASCII. After both merges, the census: **1,137 SAME, 164 LOUD, 1,610 REFUSED, 4 UNJUDGED, of 2,915 run, 2,665 by design, no WRONG**, and no probe left SAME (of the step 16 branch's own 30 by-design moves, all kept); 1,690 golden tests, 155 unit tests, 1,045 statements about perl. Stevan's Mac ran `make test`, `make sanitize` and `make census` green on the tree with step 14 (2026-11-27), 13a, 15 and 16 in it (`%e %f %g` are its libc's, and held).
**Step 13b, the whole container through a reference, is built** (2026-11-27, by Fable 5.2 under Stevan's standing instruction, after a D10 commit that made `make test` six minutes again: the driver links one runtime per run when `CURLY_RT_OBJ` names it, the oracle runs in a pool, `rt.test.ts` builds each C program once; `docs/PLAN.md`, "13b, as built"; `docs/LANGUAGE.md`, "The whole container through a reference"; T341 to T345). **`EXPR->@*`, `EXPR->%*`, `EXPR->$#*`, `@{ EXPR }`, `%{ EXPR }`, `$#{ EXPR }`** stand wherever `@a`, `%h` and `$#a` do: a list, one value (the count, the last index), `push` `pop` `shift` `unshift` `splice`, `keys` `values` `scalar`, the list of a `for` `map` `grep` `sort`, a call's arguments, `return` (list-shaped), `=`, the last target of a list assignment; **the slices `EXPR->@[...]` and `EXPR->@{...}`**, read, the one target of a list assignment, `delete` of a hash's (a slice of one is in: perl does not warn of it). **D107**: every read through undef or what is not there faults (perl dies for half and makes in silence for the other half: `for`, `keys`, `pop`, a slice); **`push`, `unshift`, `splice`, an assignment and a slice on the left make what they go through**, a variable or an element and not a read-only one, `push` before its list and an assignment after its right side (T344). **A loop over one freezes it and every container on the way** (D114, T251), not through `keys` or a count. **D109**: the whole container names what references reach and its head; a builtin through one changes what references reach, and `push`, `unshift`, `splice` and the assignments change the head they may make. **Refused**: a subscript or an arrow after the braces, wherever it stands (D108, T343: perl reads on past a blank and a line's end), and after a postfix form; a word alone or `{` first in the braces (D114); `\` before one (D110); `defined` and `length` of one; `$r->$#* = N`; `sort $r ->@*` with a blank (`sort $r->@*` is in, T345). **Only a named array sorted into itself is sorted in place** (T341: through a reference perl copies). **perl crashes** on three shapes D109 refuses (T342). **In the compiler** `deref` (`head`, `hash`, `last`) and a `deref` on `arrayop`, `hashop` and `slice` (`name` empty); `genDeref` is `genChain` with the deref for its last link, `box` a builtin's container; the lexer's postfix forms are one token, the braces a `cast` and a brace marked `deref`. **The runtime gained nothing.** The oracle's reading rule reads `%{ ... }` and `HEAD->%*` as `%h` (four fixtures, 70 in `t/checks/`). **Tests**: 2000 to 2003 from `t/models/whole.py`, 2004 by hand, the faults 2020 to 2101 from the model, 2110 to 2175 refusals from a table (`briefs/step13b-refusals.py`); 1915 to 1922 are `same` tests now; **1,843 golden tests, 156 unit tests, 1,065 statements about perl.** **Broken on purpose** (`briefs/step13b-mutations.py`): 63 of 68 caught the first time, five holes closed, two of which would have been WRONGs without their rules (a `push` that makes the head a list names, 2174; a scalar before the whole container among a call's arguments, 2175). **The census** (`make census`, sorted): of the 105 probes that waited for 13b, 41 SAME, 8 LOUD (D107 and the freeze), 36 refused by design and moved (24 `$_[0]`), the rest for 13c, 13d, 17, 18 or open; **1,178 SAME, 172 LOUD, 1,525 REFUSED (736 for a later step, 789 open), 4 UNJUDGED, of 2,879 run, 2,701 by design, no WRONG**, no probe left SAME. Green under gcc, clang, and UBSan with ASan. **13c is built since** (its paragraph follows). Doubtful or left: the defaults in "13b, as built" stand, Stevan having accepted them (2026-11-27); D77 refuses `push $r->@*` (and any store through `$r`) in a loop over `$r->@*` or `0 .. $#{$r}`, since the store may make `$r`, which is stricter than perl where `$r` is defined; `keys +{...}->%*` is refused (`keys %{ +{...} }` says it); green on Stevan's Mac since (`make test`, `make sanitize`, `make census`, 2026-11-27, on the tree with step 14).
**Step 13c, references to scalars, is built** (2026-11-27, by Fable 5.2 under Stevan's standing instruction; `docs/PLAN.md`, "13c, as built"; `docs/LANGUAGE.md`, "References to scalars"; T346 to T350, and T351 before it in a commit of its own). **`\$x`** of a `my`, a parameter or a `catch`'s variable, which then **lives in a cell**: a new one each time its `my` is reached (T240), a sub's at every call, a C-style `for`'s first part one for the loop, a file's one from the start (T255); not of a loop's variable, `$_`, `$a` or `$b` (D110, T12). **`EXPR->$*` and `${ EXPR }`** stand where a scalar variable does: read, `=`, every assigning operator, `++` and `--`, a target of a list assignment. **D107**: a read through undef or what is not there faults (perl makes `$r` in silence for `defined $$r`, a loop's list and an argument, T350), `not a reference to a scalar` for the wrong kind; a store makes the scalar, a variable or an element and not a read-only one, `=` after its right side and the others before. `ref` gives `SCALAR`, or `REF` when the scalar holds a reference; `==` by identity; D112's fault everywhere else; `die` throws one as itself. **D109 gains a part, the scalars references reach** (`CELLS`): the scalar through a reference is read where it stands and names what references reach (T346: perl reads `$$r + ($x = 5)` late, `10`); a loop over it, or over a taken scalar, may not store to a scalar a reference reaches, by any name or in a sub (D77, T347), and may store through elements; T230's rule reads its head (T348); making is checked against the right side (T349); a store by name to a sub's own scalar changes nothing a reference reached before the call. **Refused**: `$$r` (D108), anything after `->$*` or `${ }` (perl takes an arrow there: a builder's default), `\` before either, a word alone or `{` first in the braces. **In the compiler** `sderef` (`head`); `ref` has a `var`; a taken scalar's slot holds a cell and `variable` gives `RT_CELL(slot)`, a place; `genCell` is `genChain` with a scalar for its last link. **In the runtime** (`runtime/ref.c`) `RT_TAG_CELL`, an array's block of one value, and `RT_TAG_SREF`; `rt_cell_wrap`, `rt_sref`, `RT_CELL`, and 2 for a scalar in `rt_deref`, `rt_vivify` and the hops. **Tests**: 2200 to 2203 from `t/models/sref.py`, 2204 to 2206 by hand (a chain of a million cells, cycles of cells under a cap of 8 MB), the faults 2220 to 2270 from the model, 2300 to 2348 refusals from a table (`briefs/step13c-refusals.py`); 1924 a fault test now and 1928 a `same` test; **1,950 golden tests, 158 unit tests, 1,094 statements about perl.** **Broken on purpose** (`briefs/step13c-mutations.py`): 62 of 70 caught the first time, two lines nothing read taken out, six holes closed, three of which would have been WRONGs without their rules (2345 to 2347). **The census** (`make census`, sorted): of the 40 probes that waited for 13c, 13 SAME, 26 refused by design (11 D110, 7 D19 `our`, 3 D108, 2 D114, D17, D55) and moved with two more, one for 13d, one open; **1,191 SAME, 172 LOUD, 1,484 REFUSED (697 for a later step, 787 open), 4 UNJUDGED, of 2,851 run, 2,729 by design, no WRONG**, no probe left SAME. Green under gcc, clang, and UBSan with ASan. **13d is built since** (its paragraph follows). Doubtful or left: the defaults in "13c, as built" stand, Stevan having accepted them (2026-11-27); anything after `->$*` or `${ }` is refused where perl takes it; D77 for a loop over the scalar through a reference refuses every store to a scalar a reference reaches, which is blunt; green on Stevan's Mac since (`make test`, `make sanitize`, `make census`, 2026-11-27, on the tree with step 14).
**Step 13d, references in a string, is built, and step 13 with it** (2026-11-27, by Fable 5.2 under Stevan's standing instruction; `docs/PLAN.md`, "13d, as built"; `docs/LANGUAGE.md`, "References in a string"; T352 to T354). **In double quotes, `qq` and a heredoc**, after a scalar variable or an element of a named array or hash, **a chain**, each subscript after an arrow or hard after the one before, `"$r->[0]"`, `"$r->{k}"`, `"$a[0][1]"`, `"$h{a}{b}"`, each index one D91 allows and each key one D99 does; then, if it comes, **one postfix form**, `->@*` (joined with one space), `->$#*`, `->$*`, `->@[...]`; and **the braces**, `"@{ CHAIN }"`, `"$#{ CHAIN }"`, `"${ CHAIN }"`, CHAIN a scalar variable and its subscripts, hard together, blanks round it. Each piece is the node it is in code, so D107, D48 and D112 hold in a string with nothing new, and **the string is made where it stands** (T235): it names nothing for the walks and freezes nothing in a loop's list. **Refused**: a subscript after a postfix form or the braces (D114, T253); an arrow before `@` or `$` that is no postfix form (T354: text and a variable, to perl); `"$r->@{...}"` (D99, D111); `"$$r"`, `"@$r"`, `"$#$r"` (D108); code, `"@{[ ... ]}"`, `"${\ ... }"`, and anything else in the braces (D111); `qq<...>` holding an arrow, whose `>` ends the string to perl (T352). `::` after a chain is text, as perl has it; after an array's element it stays refused (D92). **In the compiler** the lexer's string pieces gain `chain`, `deref`, `sderef` and `dslice` (`scalar`, `key`, `ends` in lexer.ts), the parser maps them to 13a to 13c's nodes, the code generator joins a whole array through a reference as `@a`; **the runtime gained nothing**. **The evidence** (`briefs/step13d-review/strings.py`, after 11a's review): 390,201 generated strings classified, 51,029 of those the compiler takes run beside perl, each in a block that declares the data again (perl makes what a read goes through): **nothing differs**; 8,080 print what perl prints, every one perl warns of, dies at or prints an address for that was compiled alone faults (3,501), and the 468 that fault where perl is silent are D107's (T353: `"$#{$u}"` makes `$u` and prints `-1`). **Tests**: 2400 to 2403 from `t/models/qref.py`, the faults 2420 to 2458 from the model, 2500 to 2555 refusals from a table (`briefs/step13d-refusals.py`); 1960 to 1963 and 3833 to 3835 are `same` tests now, twelve refusals of 11a and 12b faults; **2,049 golden tests, 159 unit tests, 1,131 statements about perl.** **Broken on purpose** (`briefs/step13d-mutations.py`, the compiler alone): 35 of 39 caught the first time, one line nothing read taken out, one hole closed (2537, 2538), one breakage nothing can see. **The census** (`make census`, sorted): of the 85 probes that waited for 13d, 22 SAME, none LOUD, 60 refused by design (44 D108, 11 D111) and moved, one for step 19, 2 open; **1,213 SAME, 172 LOUD, 1,402 REFUSED (613 for a later step, 789 open), 4 UNJUDGED, of 2,791 run, 2,789 by design, no WRONG**, no probe left SAME. Green under gcc, clang, and UBSan with ASan. **14 is built since** (its paragraph follows). Doubtful or left: the defaults in "13d, as built" stand, Stevan having accepted them (2026-11-27); an arrow before a variable in a string is refused where perl prints text and the variable; the evidence's `valid` mode runs every string it takes, the other three a sample of 12,000 each; green on Stevan's Mac since (`make test`, `make sanitize`, `make census`, 2026-11-27, on the tree with step 14).
**Step 14, closures, is built** (2026-11-27, by Fable 5.2 under Stevan's standing instruction; its proposal, reviewed, moved into `docs/PLAN.md`, step 14, with D160 to D166, T360 to T376 and 38 claims in `briefs/claims14.py`; "14, as built"; `docs/LANGUAGE.md`, "Subs with no name"). **`sub (PARAMETERS) { ... }` and `sub { ... }`** where a value may begin, a statement too (T367 needs it; the proposal's text had refused it); **`EXPR->(ARGUMENTS)`**, the arrow left out after a subscript or another such call's brackets, by a call's rules (the count a fault, the context handed on, D18's fault naming `an anonymous sub`); **`\&name`**, one value for the run; **`__SUB__`** in a sub with no name. **A closure has the variable** (D161): a scalar it uses from an outer function lives in a cell (13c's `RT_CELL`), an array or hash is held by its block, new each time its `my` is reached; a file variable is reached through the context and never captured; a sub that uses nothing from outside, nested subs counted (T375), is one value for the run, kept in a file slot. **A closure over a `foreach` variable takes a copy** (a new cell each time round) **and freezes for good what the loop froze** (D162, `rt_freeze_forever`, a bit no `die` gives back); refused when the loop's list names a scalar variable anywhere, a lone range's end too (D166, T371, stricter than perl for the range); the variable stays read-only in every sub written in the loop (T372). `$_`, `$a`, `$b` are not seen in a sub with no name (T362). **A call through a reference works out its arguments, then what stands before the arrow, then `rt_code`, then the call** (T370), the reference kept in a slot for the whole call (`self`, through which every capture is read), and **to every walk it is a call of any sub a reference can be to** (D163: every sub with no name, every named one with `\&name`; `calleeChanges`, `targets`). Faults: `undef where a reference is wanted`, `not a reference to a sub` (D164); D112 for a sub's reference. **Refused** (D165, D166): `&$f()`, `&{$f}()`, `&name`, `->&*`, `$f(...)`, `sort $f LIST`, `last`/`next` out of a sub with no name (T365), an attribute, `@_`, `wantarray`, a named sub inside one, `\&name` before `->` `(` `[` `{` (T373), `name()()` and `(...)(...)` (T374), a blank before a call's bracket and `{` hard after one (builder's defaults), `__SUB__` outside a sub with no name, `my $f = sub { $f->() }` (T376). **Not built** (D160): `state`, `my sub`. **In the compiler** `anonsub`, `callref`, `subref`, `cursub`; the resolver reads a sub with no name as a function of its own (`anonOf`, `captures`, `constants`, `targets`, `loopVars`); every sub is one C type, `rt_code_fn`, handed `self`; **the generated code calls the function a reference holds, so the runtime still calls no generated code (D83)** and a call stays a C call under D68. **In the runtime** (`runtime/ref.c`) `RT_TAG_CODE`, a block of the function (`RT_TAG_FN`) and the captures; `rt_code_new`, `rt_code_capture`, `rt_code`, `RT_CODE_FN`, `RT_CAPTURES`, `rt_ref_tag`. **Tests**: 3400 to 3403 from `t/models/clo.py` (cells by hand), 3404 and 3407 to 3410 by hand with perl's answers (3408 a `die` through calls through references, 3409 a closure that drops itself under a collection at every allocation), 3405 a hundred thousand closures under the stress knob, 3406 closures in cycles under a cap of 8 MB, the faults 3420 to 3475 from the model, 3500 to 3555 refusals from a table (`briefs/step14-refusals.py`), `runtime/tests/code.c`; 999 a `same` test now and 1926 a fault test; two fixtures of the oracle's reading rule for a hash parameter of a sub with no name (72 in `t/checks/`); **2,172 golden tests, 160 unit tests, 1,169 statements about perl.** **Broken on purpose** (`briefs/step14-mutations.py`): 62 of 78 caught the first time, thirteen holes closed (3409, 3410, 3552 to 3555), three breakages nothing can see. **The census** (`make census`, sorted): of the 189 probes that waited for step 14, 87 SAME, 6 LOUD (the freeze), 58 refused by design and moved (10 of them D163's, through D76), 5 for later steps, 33 open; **1,300 SAME, 178 LOUD, 1,251 REFUSED (429 for a later step, 822 open), 4 UNJUDGED, of 2,733 run, 2,847 by design, no WRONG**, no probe left SAME. Green under gcc, clang, and UBSan with ASan. **Next: step 17, objects: proposed, answered (D170 to D177), reviewed adversarially (D178, confirmed), with what of perl's class is not wanted (D179) and its two open items answered (D187): 17a is built (its paragraph at the end of this section); 17b and 17c are not to be started without Stevan.** Doubtful or left: the defaults in "14, as built" stand, Stevan having accepted them (2026-11-27); D163 counts every sub with no name in the program, stored or not, which is blunt; the capture over a lone range with a scalar end is refused where perl's copy is exact; green on Stevan's Mac since (`make test`, `make sanitize`, `make census`, 2026-11-27, on the tree with step 14).
**The census's open refusals are read, and its corpus is larger** (2026-11-27, branch `census-read`, from 41a9025; `docs/briefs/census-open/README.md`; no decision taken and nothing under `compiler/` or `runtime/` changed). **All 822 open refusals were read** (`classify.py`, one cause each, none left over): 630 were refused by a decision already (D17's bare `shift`, 355; D56's assignment to what is not a variable, 98; D20's `$@`, 63; D22's `$,` and kin, 25; and thirty more causes) and moved to `by-design/`; 133 wait for a step (21: `%ENV`, `@ARGV`, `open`; 22: the bitwise operators; 19: regexes; 16d); **59 are truly open, five constructs the language could take in**, ranked by probes freed for the work, each measured by rewriting its probes into what the language takes and running them: `scalar @a` without brackets (10 of 10 freed, a parser tweak), `$#a = N` (8 of 8, small), `do { } while` (8 of 11, a loop kind; no loop to perl, T64), `undef $x;` as a statement (5 of 8, a parser tweak), `do { }` as a value (5 of 14, machinery); and `exists`/`delete` of an array's element, which needs holes perl's arrays have and the runtime has not (Stevan's). Rewritten to a signature, 289 of D17's 354 bare `shift`s print what perl prints: the largest lever there is, and decided. **The 178 LOUD are all documented faults**; none unintended. **The census's reason table may now ask the text at the place** (`before`, `after`), for a message the compiler gives for more than one thing; 45 tests of the census itself. **`t/census/import_more.py`** adds 304 probes (perl 5.42.0's pods 162, pvm's other `.pl` 70, PerlOnJava's unit tests 45 with Test::More rewritten to `say`, perl5-son 21, Chalk 6), each kept only when perl runs it in silence, prints, and prints the same under eight seeds: 63 SAME, 3 LOUD, 93 later, 6 open, 139 by design, **no WRONG**. The census: **1,363 SAME, 181 LOUD, 720 REFUSED (655 later, 65 open), 4 UNJUDGED, of 2,268 run, 3,616 by design, no WRONG**, no probe left SAME. Fifteen claims (`docs/briefs/claimscensus.py`). The new probes' licence (perl's pods, PerlOnJava) is to be settled with the repository's, as D82's is. **Merged into main with 17a** (2026-11-28): the census is **1,371 SAME, 181 LOUD, 600 REFUSED (531 later, 69 open), 4 UNJUDGED, of 2,156 run, 3,728 by design, no WRONG**, no probe left SAME (eight of the new probes are SAME for classes; ten more moved to `by-design/`; the reason row for `use NAME` takes 17a's message with the module's whole name, step 18's, and the row for `blessed` is gone); 2,354 golden tests, 165 unit tests, 1,400 statements about perl (20 of them `roles` rows, not run here), 45 tests of the census itself.
**Step 24's examples that no longer wait are written** (2026-11-27, in a worktree of their own beside 17a; `docs/PLAN.md`, step 24, and its Example-port table). **54 programs in `examples/`**, each `NAME.pl` and `NAME.expected`, a `same` test that `t/run.sh` and `t/checks.py` hold to perl like any other (they already read `examples/`): Opal's factorial, Fibonacci, gcd, even and odd, 99 bottles, Ackermann, Hanoi, Collatz, binomial and sum of digits, grown into programs, and 44 of the builder's own in the style a Perl programmer writes, 3,900 lines. **Every one prints what perl prints; none was WRONG** (nor 30 one-line probes beside them), so 5800 to 5999 and T620 to T629 are unused. **`examples/BENDS.md` is the product**: each program was written as Perl first, and each refusal or fault met was bent (D8) and recorded, by decision, with a judgement of how much a Perl programmer resents it. The counts, by programs: D108's dereferences without braces 28 (about 89 places, mechanical); `split` and regexes 19 and `int`/`abs` 16 (steps 19, 20, 22: the largest costs); `scalar` without brackets 11, which no decision is behind; `eval` (D20) 5; `$a`/`$b` (D55) 7; D85 4; `or die`/`or return` (D56, D146) 3; D17/D81 3; D150 2 (messages that do end in a newline, in a `sprintf` or a join); T154's string range 2 (one `1 .. "7"`); D78 2; one each for D114 (the textbook transpose), D76 with D163 (the textbook memoiser), D22, D15, D84, D89, D124, D91, D58; 11 programs needed none. **Its five to loosen**: `scalar` without brackets; `EXPR or die`/`or return`; `sort(LIST)`; D150's newline at the end of a join or a `sprintf`'s format; D114's making refusal as a runtime check; and to pull forward `int`, `abs` and `split` on a literal. **The language caught three mistakes of the builder's** that perl ran on: two undefs (D48), and an exact fraction whose products passed 2^63, which perl printed as a fraction of doubles (D35). **The tests bent too**: the oracle's reading rule rejected 14 programs where no hash order shows (among them `my (%a, %b);`, a false alarm a fixture could pin), and a game tree of 550,000 positions ran out of its 256 MB under poison. What perl does in each bend is a row of `docs/briefs/claims24.py` (36, three of them wrong as first written). The bends are a floor: the builder had read this Status first. Not done: Crayon's 25 programs (not on the machine; attaching the repository was refused), the Chalk `lib/` measurement, examples of classes (17).
**A differential fuzzer across the features is built, and ran overnight** (2026-11-27 and 28, by Fable 5.2 under Stevan's standing instruction; `docs/briefs/fuzz/README.md` has the account; branch `fuzz`). **`docs/briefs/fuzz/`**: `gen.py` writes whole programs from a seed, across every feature of steps 0 to 16 and 14, leaning on what has found WRONGs before (a name a statement has used chosen again, assignments and steps inside expressions, fourteen templates of known meeting places, a third of the programs dense, an eighth about context alone); `run.py` compiles them in one Node process a worker (`front.ts`), refusals and faults counted by message and the statement they name taken out and asked again, each run judged by `t/census.py`'s judge against perl under two seeds, WARNS a finding; `reduce.py` makes a find small; `breakages.py` breaks the compiler and runtime three ways (an operand order, a slice off by one, a late read made early) and the fuzzer saw each, in 70, 2 and 91 programs. **It found four traps, each fixed** (two as WRONGs, T602 and T603; T600 as a WARNS; T601 by hand beside it): **T600** and **T601**, a sub called for nothing works its value out for nothing to perl, so a range it gives back is a flip-flop, `(LIST) x N` and `reverse` work on one value, a sort is skipped and a call among them is for nothing too: **D245**, the sort skipped (codegen's `genVoid`) and the other three a fault (`shapes.ts`, `voidOneValue`); **T602**, an index or key of a chain that frees the container before it, `$v->{f()}` with `f` assigning `$v`, where perl reads a freed container or dies: **D246**, refused (`checker.ts`, `checkHops`); **T603**, a list repeated by 1, or by a count perl folds to 1, in a branch of `? :` or after `&&`, `||` or `//`, where perl 5.42 folds the repeat away and loses its place (garbage, or all its memory): **D247**, refused. Tests 5700 to 5705 and 5720 to 5739 (`docs/briefs/fuzz/refusals.py`), claims in `docs/briefs/claimsfuzz.py`. D245 to D247 are the builder's defaults, Stevan's to overturn. **Totals**: about 9,040 programs and 63,975 runs held to perl (a program is run again after each repair, about seven times): 6,567 SAME, 56,946 LOUD, 451 UNJUDGED (perl out of memory, not ending, or running away), 5 WRONG (two real, three the judge's own, since mended: perl stopped before it wrote what the program had) and 4 WARNS (three T600, one perl's `Deep recursion`, D67); 6,380 of 8,200 programs refused as first written. A second run on fresh seeds with every fix in (2,300 programs, an hour) found nothing, and every kept find was run again: refused, a fault, or the judge's. **The rate was 37 programs a minute at best**, two workers on a machine others were loading, so the run was nine thousand programs, not the thirty thousand asked for or the hundreds of thousands hoped for. **What it does not cover** is in its README, and the plainest of it: nine runs in ten end in a fault and are checked only up to it, so it finds a program that prints what perl does not and cannot see a fault or refusal stricter than it need be; nothing of step 17a on; an hour with nothing says the easy finds are gone, not that none is left.
**Step 16d, and what the census's reading asked for, are built** (2026-11-27, branch `step-16d` from `census-read`, by Fable 5.2 under Stevan's standing instruction; D250 to D262, the builder's recommendations, his to overturn; `docs/PLAN.md`, step 16, "What the census's reading asked for", "16d" and their account "as built"; T660 to T672; `briefs/claims16d.py`, 84 rows). **The census's part**: `scalar @a`, `scalar %h`, `scalar $r->@*` without brackets, an operator that binds tighter after them refused (D250); **`$#a = N;`**, and through a reference, a statement with `=`, a fault below -1 (T660), a change for D76, D77 and the freeze (D251); **`undef $x;`**, `undef @a;`, `undef %h;`, an element, through a reference: the assignment it is, a statement, a slice refused (T661, D252); **`do { } while TEST;`** and `until`, the block first, no `last` or `next` with no label in it, no label on it (T64, T662), a `my` or a `die` in its test refused (T663: perl loops for ever) (D253, amending D58); and, asked for by the examples track, **`EXPR or die LIST;`**, `or return`, `or last`, `or next`, `and` likewise, `STATEMENT unless EXPR` written the other way round, a `my` on the left the statement's, a list assignment on the left refused (T670) (D260, amending D56 and D146); **`sort(LIST)`** with the bracket hard against the word, every bare refusal holding inside (T671) (D262, amending D89); and D150's message ending in a newline through a concatenation or a `sprintf`'s literal format (D261). **16d**: **`substr($s, O, L, R);`** a statement on a scalar variable, lvalue `substr` cut (D254); **POD**, `__END__`, `__DATA__` where a statement may begin (T666: `=cut` alone begins POD; T667: a `# line` in POD counts, refused), **`__LINE__`** the token's line (T665), **`__FILE__`** the path (D255); **the case escapes** `\U \L \Q \E \u \l`, a plain subset (a run in a run refused, `\F` refused), and `quotemeta` (D256); **`uc`, `lc`, `ucfirst`, `lcfirst`, `quotemeta` past ASCII by perl's own tables**, generated from perl 5.42 into `runtime/cases16d.c` by `briefs/step16d-cases.py`, every character checked against perl, `uc` of two U+0345 together a fault (T664) (D257); **`scalar reverse LIST`**, an empty list a fault (T672: perl reverses `$_`), `reverse` by context still refused (D258). **D259, overturning D81's note and Stevan's to veto**: a loop over one range freezes nothing its ends name, D77 and D166 do not hold for it, since perl works the ends out once (T668, T669, T172): `for my $i (0 .. $#a) { $a[$i] = ...; push @a, ... }` runs as perl runs it. **The review was the builder's own** (no second agent could be spawned there): generators held to perl in `briefs/step16d-review/` (part 1: 600 programs; part 2: every character's case mapping, 200 escape strings, 60 `substr` programs; part 3: 200 loops), no WRONG. **In the runtime** `runtime/more16d.c` and the generated `cases16d.c`, which rt.c includes. **Tests**: 6000 to 6006 `same`, 6020 to 6034 faults, 6050 to 6098 refusals (the census's part); 6100 to 6106, 6130 to 6143, 6160 to 6178 (16d); 6200 to 6202, 6220 to 6224, 6250 to 6252 (the lone range); all from `briefs/step16d-tests.py`; 768, 2146, 209, 2636, 2820, 2821, 3109, 3110, 3537, 762, 868 and 972 moved kind (refusals or faults then, perl's answers now), 110, 158 and 159 with the `str` model; the oracle's reading rule takes `undef %h` (two fixtures); **2,293 golden tests**. **Broken on purpose** (`briefs/step16d-mutations.py`): 64 breakages of the runtime and every pass, 60 caught the first time; four holes closed (6097, 6098, and new lines in 6103 and 6200: a concatenation over two lines that ends in no newline, `$#{$r} = N` making a scalar the loop names, `__LINE__` in an expression over two lines, a lone range under a plus), and all 64 caught on the second run. **The census** (from census-read's 1,363 SAME, 181 LOUD, 720 REFUSED, 655 later and 65 open, of 2,268 run): **1,415 SAME, 170 LOUD, 668 REFUSED (639 later, 29 open), 4 UNJUDGED, of 2,257 run, 3,627 by design, no WRONG**, no probe left SAME; of the 85 LOUD probes that were the freeze, 12 are SAME now and 73 stay LOUD: they walk the array itself (`for my $x (@a) { $a[0] = 7 }`), which the reading had counted as the range's. **Its independent review** (2026-11-28, a second reader with a differential driver of its own, `briefs/step16d-review/reader/`, 9,872 programs by hand and from generators, on the tree with the fixes 4,933 SAME, 930 LOUD, 3,710 refused, 293 perl does not compile, no WRONG; `briefs/step16d-review/README.md`, and `PLAN.md`, "What the independent review found") **found five ways to be WRONG, T673 to T677, each fixed**: `uc` of a U+0345 before a combining mark, where perl moves the capital iota past every mark (a fault now, the marks perl's own, in `cases16d.c`; D257 amended); a `\u` or `\l` first in a run, which perl ends with the run but for `\L\u` and `\U\l` (as perl has it now, `\E` hard after one refused; D256 amended); `$#a = N or die`, where perl warns `Found = in conditional` (refused; D251 amended); POD after the block of a `do`, `map`, `grep` or `sort` and in a `for`'s brackets, and `=_x`, none of which perl compiles (refused; D255 amended). What stood: D259 over 1,347 programs, D260 but for that over 2,249, D261 over 952, D250, D258 and D262 over 2,043. Tests 6260 to 6273 (`reader/tests.py`); twelve more claims; **2,307 golden tests**; nine breakages of the fixes added to `step16d-mutations.py`, each caught; the census unchanged (1,415 SAME, 170 LOUD, 668 REFUSED, 4 UNJUDGED, of 2,257 run, no WRONG). Doubtful or left: D259 is Stevan's to veto; `do { }` as a value, `exists`/`delete` of an array's element and a bare `shift` are not taken, as asked; `\F` is cut; `quotemeta` came in as a word with `\Q`; the parts share one build commit, after their proposal's. **Merged into main with 17a** (2026-11-28; main had the census's reading, the examples and the fuzzer's D245 to D247 by then): the lexer takes `__END__` after a whole name is read (`A::B`) and before a name's place, so a method named `__END__` is refused; the reason row for `blessed` stays out and `\N{...}`'s is D43's; 70 programs of 16d's constructs in a method, on a field and on an object, and beside D245 to D247, were run beside perl: 49 the same, 14 refused, 7 a fault, **no WRONG** (`$self` is read-only to `undef` and `substr` of four, D175; `uc`, `quotemeta`, a case escape and `scalar reverse` of an object are D112's fault; `$#a = N` on a field a loop is over is the freeze's; `undef $v`, `undef @a` and `$#{ $v } = N` in an index are changes to D246); **2,515 golden tests and 54 examples, 165 unit tests, 1,568 statements about perl** (20 of them `roles` rows, not run here); every probe of `by-design/` was compiled again, and the seven the language now takes (five since steps 13d and 16c, two for 16d's `sort(...)` and D259) moved back to `run/`, each SAME; the census **1,430 SAME, 170 LOUD, 548 REFUSED (515 later, 33 open), 4 UNJUDGED, of 2,152 run, 3,732 by design, no WRONG**, no probe left either side's SAME; green under gcc, clang, and UBSan with ASan.
**Step 22, numbers and time, is built: 22a to 22c** (2026-11-27, by Fable 5.2 in a worktree of its own, branch `step-22` from 41a9025, beside step 17a; D200 to D208, the builder's recommendations under Stevan's standing instruction; `docs/PLAN.md`, step 22, has the proposal, its review and "22, as built"; `docs/LANGUAGE.md`, "Numbers and time"; T470 to T489; `briefs/claims22.py`, 86 rows). **22a**: `int`, `abs`, `sqrt`, `sin`, `cos`, `exp`, `log`, `hex`, `oct`, named unary operators (D41), and `atan2(Y, X)` in brackets. **`int` and `abs` give an Int where perl gives an integer** (D201: `int(1e17)` is `100000000000000000`, `int(-2**63)` stays a float, T470; `abs` of an integral Num is the Int, of a string with a point the Num, T471, T487), a fault where perl's integer is unsigned (`int(9.3e18)`, `abs(-2**63)`). The float functions are the C library's (D202): `sqrt` below zero and `log` of zero or below fault (perl dies, T481), an underflow is noted for D151 (T472), and **a negative zero to `atan2`, and a minus-zero string to any of the six, fault** (T79, T484). **`hex` and `oct` take exactly what perl takes in silence** (D203, T473: `briefs/step22-hexoct.py` holds the rule to perl over 204,205 strings), its silent stops (`oct("755 ")`) and anything past 32 bits faults. **22b**: `& | ^ ~ << >>` and `&= |= ^= <<= >>=`, numeric as under `use v5.42` (D204): each operand a whole number by `substr`'s rule, as its 64 bits; **perl's unsigned answer, a fault from 2^63** (`~5`, `-1 | 0`, `1 << 63`, T474), so `~` of a number not below zero always faults; a negative shift count the other way, 64 or more 0 (T476); undef is 0 on the left of `|=` and `^=` alone (T477); `&.` and its kin cut by name (T46); **a numeric comparison without brackets as an operand of `&`, `|` or `^` refused** (D208, T489, the review's: perl warns unless it folds); the file-handle guess takes `~` and `<<` after `say $x` and after `atan2(` (T478). **22c**: **`rand` and `srand` are perl's drand48, ported** (D205, T480: a seeded program prints perl's numbers on every machine); `srand`'s argument an Int of 0 or more, a whole Num below 10^15 or digits alone, its value that number or `0 but true` (T479); both bare where an expression ends or before an operator that cannot begin a value (T485, T488), both statements. **`time`, and the virtual clock** (D206): a fourth knob every program reads, **`CURLY_TIME`**, which `t/knobs.sh` sets to 1800000000, so no test sees the real clock (the census runs under it too). D53 folds the new builtins and operators, not `rand`, `srand`, `time` (T482). **Left as 22d** (D200): `localtime`, `gmtime`, `sleep`, `times`, `use integer`, `ceil`, `floor`. **In the runtime** `runtime/num.c`, which `rt.c` includes, and three words of the context; **in the compiler** rows of `names.ts` (a named unary operator's `bare`, `effect` and `volatile`, the `term` kind), five rows of perlop's table live, no new node. **The review** (`briefs/step22-review/FINDINGS.md`, a separate Claude Code process, since this session could spawn no agent) found one WRONG in the text (T487, which the build had already met) and the precedence warning (T489); D208 answers its nine findings. Tests: 4400 to 4402, 4500, 4501 and 4600 from `t/models/numfn.py`, 4601 and 4602 `new` tests of the clock, 4603 by hand, the faults 4440 to 4477, 4540 to 4558, 4640 to 4655 and the refusals 4660 to 4697 from `briefs/step22-tests.py`; 2656's message moved (`<<` after a value is the shift now); **2,292 golden tests, 160 unit tests, 1,445 statements about perl** on this branch. **Broken on purpose** (`briefs/step22-mutations.py`): 73 of 77 caught the first time, one hole closed (perl does not fold `rand`, 4603), two breakages nothing can see; the second run 75 of 77. **The census** (sorted): of the 37 probes that waited for step 22, 18 SAME, 1 LOUD, 7 wait for 22d, the seven `srand` probes moved back from `by-design/` (two SAME, five D55); **1,323 SAME, 182 LOUD, 1,212 REFUSED (402 for a later step, 810 open), 4 UNJUDGED, of 2,721 run, 2,859 by design, no WRONG**, no probe left SAME. Doubtful or left: the float functions print the C library's digits, not yet run on the Mac, whose library also sets no errno (D151 rests on the subnormal test there); 22d. **Merged into main with 17a** (2026-11-28; main had 16d, the census's reading, the examples and the fuzzer's D245 to D247 by then): the lexer has `term` beside `curclass` for what an operator follows; the parser refuses a comparison beside `isa` and then one as an operand of `&`, `|` or `^`; `'<<=' is not in the language yet` and its kin left the lexer's tests and the census's reasons, `bless` stays D19's and `use NAME` step 18's; `BY-DESIGN.tsv` is step 22's row where both sides had one, held to the files in `by-design/`, every one of which was compiled again and none compiles; 78 programs run beside perl (the functions and the bit operators handed an object, a reference or `$self`, in methods and on fields, `->&` beside `&`, `isa` beside `|`, `&`, `<<` and beside every named unary operator, 16d's constructs beside them, D245 to D247 beside them): 47 the same, 10 refused, 21 a fault, **no WRONG** (`1 << $o isa A` is `(1 << $o) isa A`, to perl too; `(7) x (1 << 0)` and `x int(1.5)` in a branch are D247's; `if ($x = 1 << 2)` D53's); **2,635 golden tests and 54 examples, 165 unit tests, 1,654 statements about perl** (20 of them `roles` rows, not run here); the census, sorted, twelve probes that waited for step 22 moved to `by-design/` behind `$|` (D22) and an assignment to what is not a variable (D56): **1,455 SAME, 175 LOUD, 494 REFUSED (460 later, 34 open), 4 UNJUDGED, of 2,128 run, 3,756 by design, no WRONG**, no probe left either side's SAME; green under gcc, clang, and UBSan with ASan.
**Step 21a, the outside but files, is built** (2026-11-27, by Fable 5.2 under Stevan's standing instruction, in the worktree `step-21` cut from 41a9025 beside 17a; `docs/PLAN.md`, step 21, has the proposal, the review, "21a, as built" and 21b and 21c in outline; `docs/LANGUAGE.md`, "The outside"; D210 to D221, the builder's recommendations; T500 to T516; `briefs/claims21.py`, 85 programs, whose rows may give perl stdin, arguments and an environment). **`<STDIN>`** is the next line or undef where one value is wanted and every line left where a list is, wherever an array is its count or its elements (D211, T508); each byte a character, or UTF-8 under `use open` with every malformation perl warns of, and a character cut short, which perl drops in silence, the fault `malformed UTF-8 read` (T502); **`while (my $l = <STDIN>)`** and `while ($x = <STDIN>)` tested with `defined`, every other loop shape perl rewrites refused, and `while (<STDIN>)` (D212, T501, T511); an element assigned a line refused when working it out reads or calls, perl reading the line into the element after (D213, T508); once a line is read, a `die`'s or `warn`'s message ends `, <STDIN> line N.` (T516, found by the review); **`eof(STDIN)`** only (D214); **`@ARGV`** an array and **`%ENV`** a read-only hash (`%ENV is read-only`), filled as the program starts, bytes as characters, `my` of either refused (D215, D216); **`exit`** a statement, a named unary operator's argument, the low eight bits, no `try` catches it (D217); **STDOUT** beside STDERR, and `printf` to either formats (D218), which mends **T500, a WRONG since the merge of 15b and 16b**: `printf STDERR` printed its format as text; `chomp(my $x = EXPR)` (D219). **D220: perl and the program see one environment in every check** (`PATH`, the knobs, the test's `# env:`; `t/run.sh` runs the program under `env -i`), and `t/oracle/Warned.pm` marks `exit`, closing two of "The checks themselves"'s items; D221: `finally` and `defer` stay refused. **In the runtime** `runtime/io.c` (`rt_readline`, `rt_list_add_lines`, `rt_eof_stdin`, `rt_argv`, `rt_environ`, `rt_exit`, `rt_printf_err`), `rt_run_args`, `RT_FROZEN_READONLY`, the lines read counted in the context. **Tests**: 4700 to 4716, 4719 and 4720 to 4733 from `t/models/io.py`, 4717 and 4718 by hand, the faults 4740 to 4766 from the model, 4800 to 4850 refusals from a table (`briefs/step21-refusals.py`); 2788, 2846 and 3144 are `same` tests now; three fixtures of the oracle (`dies-exits`, `same-env-machine`, `same-env-knob`). **The review** could not be a second agent's (none could be started), so it was the builder's own pass held to perl (`briefs/step21-review/contexts.py`, 74 places a readline stands, seven inputs, both `use open`s): 1,020 programs, one WRONG (T516), mended. **Broken on purpose** (`briefs/step21-mutations.py`, the runtime and every pass): 51 of 55 caught the first time, three holes closed (4719 and 4763 to 4766), one breakage nothing can see; run again whole, 54 of 55. **The census** (`make census`, sorted): 49 probes are SAME that were refused (45 at `%ENV`, `@ARGV` or `exit`, four of step 21's rows), 4 LOUD (three change `%ENV`, D216), 11 that stopped at `open` stop at `<$fh>` now, still 21b's, and 3 are refused by design (D211: `<DATA>` and a glob) and moved; **1,349 SAME, 182 LOUD, 1,195 REFUSED (435 for a later step, 760 open), 4 UNJUDGED, of 2,730 run, 2,850 by design, no WRONG**, no probe left SAME. Doubtful or left: no second reader looked at the proposal; a header cannot hold a byte past ASCII, so non-ASCII arguments and environment are held to perl by claims alone; `printf(STDOUT ...)` and `chop(my $x = ...)` refused where perl takes them; **21b and 21c are not built** (files, handles as values, `print {$fh}`, `$!`, a clean directory per run; file tests and directories): the next to take step 21 starts with 21b's proposal; not yet run on Stevan's Mac. **A second reader has reviewed 21a since** (2026-11-28, Fable 5.2 in a session of its own that did not build it; `briefs/step21-review/README.md`, with its driver and cases in `reader/`): 3,829 runs of about 2,400 programs beside perl, stdout, stderr and the exit status each compared, and **six ways to be WRONG, T517 to T522, all mended**: `exit - 1` and `exit-1`, which perl warns of as of `length - 5` (refused, T94's rule); a line assigned on the left of `&&` or `||`, which **`if (my $l = <STDIN>) { ... }` with no `else`** is to perl, and `unless` and the modifiers, where perl warns `Value of <HANDLE> construct can be "0"` (refused; with an `else` or an `elsif`, in an `elsif`'s test, in `? :`, under `!` and on the right of `&&` perl is silent and it stays in); a line read beside a constant test, `1 && <STDIN>`, `1 ? <STDIN> : 2`, which perl folds away and then reads the element first or tests a loop's line with `defined` (refused); **a sub that gives `<STDIN>` back, called for nothing, reads one line and not all** (agreed: a given list's items are built so, `addItem`'s `given`); `chomp(my $x = EXPR)` ending a sub or a block was worth the string where perl's is a count (no value now, D130). **D222** (the two refusals; `//` refused with `&&` and `||` though perl is silent) and **D223** (`PATH` is `/usr/bin:/bin` for perl and the program in every check, not the machine's) are the reviewer's defaults, Stevan's to overturn. Tests 4851 to 4874 refusals (`step21-refusals.py --review`), 4880 and 4881 faults, 4890 to 4892 `same`, the fixture `same-env-path`, 42 more claims. Not WRONG and written down: the two streams in one pipe are in the order the program wrote them, where perl holds stdout in its buffer (`LANGUAGE.md` says so now). Not done: the builder's `contexts.py` was not rerun after the mending, nor `step21-mutations.py` extended; `make sanitize` and the census were not rerun by the reviewer.
**Step 21b, files and handles, is built** (2026-11-28, by Fable 5.2 under Stevan's standing instruction, in the worktree `step-21`, after 21a and its second reader; `docs/PLAN.md`, step 21, has "21b, the proposal", "What the review found (21b)" and "21b, as built"; `docs/LANGUAGE.md`, "Files"; D270 to D286, the builder's recommendations and, for D284 to D286, the review's defaults; T680 to T696; the `STEP21B` rows of `briefs/claims21.py`, 81 programs, whose rows may name files). **`open(my $fh, MODE, PATH)`**, brackets and three arguments always, MODE one of the literals `'<'`, `'>'`, `'>>'`, the first argument `my $fh` or a scalar variable, the name one value by how it is written (D285, T694: to perl it is a list); worth 1 or undef, and the variable holds a handle either way, one it held opened again in place (T685, T686). **`open(...) or die LIST;`** and `|| die`, and after `close(...)`: the one statement that is two joined (D274). **A file handle is a reference** (D271): `ref` gives `GLOB`, every rule of D112, copied, stored, thrown. **`<$fh>`** is `<STDIN>` with another handle, every rule of 21a and its review (D281); `eof($fh)`; **`print $fh LIST`**, `say`, `printf`, by perl's own guess of what is a handle, narrowed, and **`print { EXPR } LIST`**, the handle worked out before the list (D278, T683, T684); `close($fh)` and `close $fh;`. **`$!`** is a string, the system's words, read only while the last `open` failed (else the fault `$! where no open has just failed`, D273), and it stands only in a string or alone on the right of `=` to a scalar variable (D284, T695: perl reads its own variable late, `say $!, f();` says what `f` left). **Three pieces of perl's state had to be faced.** (1) **errno**: an uncaught `die` exits with it when it is not 0, and an `open` that works leaves 25 (ENOTTY: perl asks whether the file is a terminal), one that fails the system's number, a read that meets the end of its input 0, `eof()` nothing; **the language keeps perl's errno** (D272, T680, T681; D151 stands for an underflow), held by `briefs/step21b-review/errno.py` over every golden test perl runs, **which every step that adds something that could move errno must rerun** (21c's file tests, 22's `log` and `sqrt`). (2) **The handle read last**: a `die` or `warn` with no newline names it and its line while it lives, which a collector cannot know, so **such a message while a file's handle that has given a line is not closed is a fault** (D279, T682); stdin's is exact as before. (3) **What is written and not yet in the file**: perl holds back 8192 bytes and closes a handle the moment it is dropped, so **no file is open twice when one of the two writes** (a fault, after a collection, D276, T692), and then the runtime buffers as it likes and a collection closes a dropped handle. Faults (D275, D277): what is not a plain file, a NUL or a character past ASCII in a name, a read, write, `eof` or `close` of a handle that is not open or is open the other way (perl is silent for a second `close`). Bytes and characters are stdin's and stdout's (D280). **Refused**: two-argument `open`, a mode with a layer or a `+` or worked out, a bareword handle, `<$h{fh}>` (a glob), `print $fh (...)`, `print $fh \...`, `print($fh ...)`, `open(...) or` anything but `die`, a `my` in `open` under a modifier or in an argument, `$!` outside a string, `${!}`, `%!`, `binmode`, `seek`, `$/`, `$.`. **In the compiler** `open` is built from nodes the tree had (the builtin named for its mode, of the path and of the target assigned `open handle`), `print` to a handle is a `call` with `to` whose first item is `print handle`, a `readline` has a `handle`; the lexer marks the handle variable and the handle's brace. **In the runtime** `runtime/file.c`: `RT_TAG_GLOB`, an `rt_file` for each handle on the context's list, closed between a collection's mark and its sweep; `io.c`'s reading takes any `FILE *`; `unwind.c` exits with perl's errno. **D282: every run of a test is in a directory of its own**, perl's and the program's, with the files its `# file: NAME=bytes` headers name (`t/run.sh`, `checks.run_dir`, the census). **Tests**: 6400 to 6412 and 6420 to 6433 from `t/models/file.py` (a file is bytes, a handle a record), the faults 6440 to 6500 from the model, 6520 to 6608 refusals from a table (`briefs/step21b-refusals.py`), `runtime/tests/file.c`, four fixtures of the oracle; 2656 is a fault test now, and the messages of 1937, 3145, 4818, 4819 and 4827 to 4830 changed; **2,490 golden tests, 161 unit tests, 1,567 statements about perl**. **The review** was the builder's own again (no second agent could be started): `hunt.py`, 3,453 programs in seven families beside perl in directories of their own, found nothing of 21b's; **reading perl's account of `open` and `$!` against the build found two WRONGs, T694 and T695**, mended (D284, D285), **and reading perl's lexer a third, T696, in steps 10a and 15**: `warn $x -1;`, `die $x -1;`, `join $x -1, ...` and `reverse($x -1, 2)` do not compile under perl, which guesses a file handle after every list operator, and the compiler had run them; refused now by T111's rule (D286). **Broken on purpose** (`briefs/step21b-mutations.py`): 104 of 115 caught the first time. Eight holes, closed: a handle a sub dropped, with no collection at every allocation (6409, and the runtime's own test run without the knobs too); a handle opened again while it is open for writing (6403); the system's limit on open files, which no test met on a machine that allows 20,000 (a run has 256 now, D282); `printf` to a handle not looked at for a character past ASCII (6500); the end of a file looked for again (6433); `print $x if`, `print $x x 2` and `print $x != 2` taken for a handle (6411). Two lines nothing read, taken out. One breakage nothing can see: `open` worth `true` where perl's is `1`. Run again whole, after the holes were closed and T696 mended: 113 of 114, the 114th that one. **The census** (`make census`, sorted): the census's probes have no files to read, and 20 of those that stopped at `open` or `<$fh>` open one in memory, `open($fh, '<', \$text)`, which is not in the language: 5 are LOUD (D112's fault, the name being a reference), 15 are refused by design (D110) and moved, with 3 more (2 D270, 1 D55); 2 wait for step 19 and 1 for 21c; none is SAME that was not. **1,349 SAME, 187 LOUD, 1,172 REFUSED (426 for a later step, 746 open), 4 UNJUDGED, of 2,712 run, 2,868 by design, no WRONG**, no probe left SAME. Green on the final tree: `make check`, `make test`, `make census`, `claims.py`; **not finished**: `make golden-clang` (2,333 of 2,490 passed, none failed, when the session ended) and `make sanitize` (run only over 21b's model tests, before the review's amendments). Doubtful or left: **no second reader, and 21a's found six where its builder found one**; errno is a claim about the whole language, held by 295 programs; D279 will be met by ordinary programs (a `die "bad line"` in a loop that reads a file); a handle dropped in a block and its file opened again in the same function can fault where perl is fine; nothing run on a Mac (`isatty` is asked, not assumed); **21c is not built** (file tests, `unlink`, `rename`, directories), and must see D272 and D276. **A reader who did not build 21b has reviewed it since** (2026-11-28, Fable 5.2 in a session of its own; `briefs/step21b-review/INDEPENDENT.md`, its driver and ten files of cases in `reader/`, which compare the files a run leaves too): 10,292 programs beside perl, and **three ways to be WRONG, T697 to T699, one cause, mended (D287, the reviewer's default)**: perl takes a handle before the rest of its statement is worked out and counts no reference for it, so `print $w drop(), "t";` where `drop` assigns `$w` writes nothing under perl (`print() on unopened filehandle`) and wrote `st` here (refused: no item of the list of a `print`, `say` or `printf` to a handle may change what gives the handle); `open($fh, '<', f())` where `f` assigns `$fh` dies under perl and opened another variable's handle here (refused: the name may not change the variable); and the name sees a handle in the variable, `open($fh, '<', defined($fh) ? 'a' : 'b')` opens `a` (agreed: **`open` makes or takes its handle first, then works its name out**, and the runtime's three functions take the handle first). Tests 6609 to 6618 (refused), 6630 and 6632 (`same`), 6631 (a fault); 12 claims; five breakages more and one of the builder's rewritten, the 119 run again whole, 118 caught and the builder's one that nothing can see; **2,503 golden tests, 161 unit tests, 1,579 statements about perl**; green under gcc, clang, and UBSan with ASan on the final tree. What stood: errno over 2,740 sequences, `$!`, D276, D279, the guess of a handle. **Mended since (T700)**: `for (...) { open(my $fh, '>>', 'log.txt') or die ...; print $fh ...; }` with no `close` was D276's fault the second time round, the `print` having left the handle in a temporary slot (and a block's `my` in its own) that the collection still saw; now a frame in a call of a sub or in an `open` says which slots it uses (the variables in scope, by the resolver's count, and the temporaries made), a collection empties the rest (`rt_frame`'s `live`, `base` and `top`), and a `map`'s, `grep`'s or `sort`'s list and variables are let go as it ends, so it runs as perl does, three stores a call (about 3 per cent on a loop that calls a sub each time) and no rule changed. Tests 6633 to 6645 (`same`), 6646 to 6650 (the D276 faults that stay), a case of `runtime/tests/collect.c`, fifteen breakages more in `step21b-mutations.py`, all caught. **Merged into main (2026-11-28)**, after 17a, 16d and step 22 (`docs/PLAN.md`, "21 merged with 17a, 16d and 22"; `docs/briefs/merge-21/`, 124 programs beside perl, 87 the same, 23 a fault, 14 refused, no WRONG): T700's watermark is set before a method call and a `new` too (a class's `$self` is its first depth slot, its fields no slots of a frame; 6900, 6901, each red with the arming taken out); **D290**, `open(...) or die` is D260's rule, so `or return`, `or next`, `or last` after `open` are in and a modifier after `or die` is refused (6538 a `same` test, 6902); `do { } while ($l = <$fh>)` is tested with `defined`, as perl does; **T720, a WRONG of the merge alone, found by the golden suite and mended**: D245's code for a call for nothing built what a sub gives back as a list, so `sub f() { return <STDIN> } f();` read every line where perl reads one (6904); `(<STDIN>) x N` given back to a call for nothing is D245's fault (6903); `RT_TAG_GLOB` is 16; `rand <` is D207's refusal again and a heredoc right after `print $fh` is written to the handle (2656 is 21b's fault test); errno (`step21b-review/errno.py`, which now stops before `__END__`) over every golden test perl runs, step 22's included, nothing unexplained, and step 22's functions beside an open and an underflow, constant and at run time, each the same or a fault; **2,989 golden tests and 54 examples, 167 unit tests, 1,874 statements about perl** (20 of them `roles` rows, not run here); the census, sorted: **1,507 SAME, 184 LOUD, 413 REFUSED (378 later, 35 open), 4 UNJUDGED, of 2,108 run, 3,776 by design, no WRONG**, no probe left SAME; green under gcc, clang, and UBSan with ASan (both passes).
**Step 8, subs** (D67 to D73; `docs/PLAN.md` has the build's own
account). **A sub** stands at the top level, always with a
signature, and is called with brackets, before or after it is
written. Its name is not a word of perl's (`names.ts` has perl's own
keyword table, 266 words, and what `use v5.42;` brings in), not `v`
and digits, and not used twice. **A parameter** is `$p`, `$p = E`,
`$p //= E`, `$p ||= E`, or a placeholder; a copy; **a sub copies
each argument as its parameter's turn comes, a default running in
between** (perl's order, T144), so an argument that is a variable is
read late (T1) and a `//=` default is seen by the arguments after
it. **A wrong number of arguments is a fault**, after they have all
run. **`return` is a statement**, with an `if` or `unless` or
without. **A sub's value** with no `return` is its last statement's
when that is an expression with no modifier (a value alone is a
statement there and nowhere else), and `true` after a `say` (D70);
any other ending has none, and using it faults, void calls aside
(D18, T145). **Context** is perl's three, handed on by `return`, a
last statement, `? :`, the right of `|| && // and or`, brackets and
a unary plus (T146): a sub that returns nothing is undef to a
scalar and a fault where perl wants a list (D71), until step 10.
**A file variable**, a `my` at the top level, has a slot of its own,
is undef as the program starts, and its `my` stores nothing (T134,
T147): a sub written after it may be called before it. **Nothing
happens at 100 calls deep** (D67: `no warnings 'recursion';` keeps
perl as quiet, and a test that goes deep carries it). **The limit on
depth is the implementation's** (D68): the open frames count 16
bytes a slot and 1 KB a call, and past 4 MB the next call is
`recursion too deep`, about 3,700 deep for a small sub; a program
given less than 8 MB of stack stops before it starts. D68 lists what
keeps a call free to stop being a C call at step 29. **Refused at
step 8**: a sub in a block, a loop or a sub (T31), with no
signature, named for a word of perl's, named twice; a call with no
brackets, of a sub the program doesn't have, with two commas
together (T137); a minus hard against one letter, anywhere (T135:
`-e(2)` is a file test); a blank between a name and its bracket
first after `say` or `print`, through any brackets (T136); `return`
as a value, after `and`, in a default, outside a sub, with a `while`,
with a word operator after its value (T139); a required parameter
after an optional one, a parameter named twice, a `my` of a
parameter's name (T141); `(...) x N` as an argument, after `return`
or as a last statement (T143); a value alone that is not a sub's
last statement or has a modifier; **a row of dots in which a later
piece calls a sub that can change a variable an earlier piece reads,
worked out over the whole program** (D69, T132; the left of `.=` is
the first piece). **Its adversarial review found four ways to be
WRONG and three shapes perl refuses** before anything was built
(T143 to T148, `briefs/step8-review/`); D73 has what was done about each. **What the build
found**: step 5 had every statement end in a semicolon, the last in
a block too, so `sub f($x) { $x * 2 }` was refused; **D75, his: the
last statement of a block may leave it out** (not the file's last;
905, 906, and 604 is a `same` test now). T132 to T142 were found proposing
the step, and `briefs/step8-names.py` and `step8-stack.c` are its
evidence for names and for the limit. **What step 8 hands step 9**:
a list-shaped `return` and D71's fault wait for lists; a runtime
function that holds more than one value opens a frame, which counts
against the limit on depth like any other; step 10's `sort` with a
block is the first thing that will want the runtime to call
generated code, and D68 says it has to say how. `docs/briefs/step4-comparisons.py`
holds step 4's rule for comparing to perl under every past of each
operand: 57,376 comparisons, no new fault needed. **What every step
must ask again**: whether a value's past shows anywhere the
rules don't fault. The claim was refuted once (T92), by a review,
after the builder's own search had passed it. The evidence is kept:
`docs/briefs/step2-perl-numbers.py` (D35 against perl, 129,801
operations), `step2-history.pl`, `step2-literals.py` (perl reads and
prints floats as C does; run it on a new machine), and
`step3-strings-as-numbers.py` (D40 and D45 under every past of every
operand: 41,594 operations, perl having more than one answer for
9,596, the rule never giving a value perl doesn't). One risk to watch
on the Mac: `**` with a fractional operand is the C library's `pow`.
**Roles come up at step 17, not 27**: Stevan wants them a key part of
the object system, and step 17's proposal takes them up; `PLAN.md`,
step 17, names the five repositories to read first
(`stevan/p5-roles-algebra`, `stevan/p5-core-role-tests`, and since
2026-11-27 `stevan/p5-MOP`, `stevan/p5-UNIVERSAL-Object` and
`stevan/Cor`, a 2020 compiler from a class syntax to the two before
it, from the early days of the Corinna spec work, `master` its newest
state and its branches older ones merged; a `:REPR` attribute was
planned there and not written), and
**D180 to D185, Stevan's (2026-11-27)**: both adapted, not copied;
an instance of more representations than a hash, with a construction
protocol a class can hook (D180); **roles refereed by a perl with his
roles**, the branch `slittle/roles-v3-pr` of `stevan/perl5` made a
patch to 5.42.0 for `patchperl` (D181); **the runtime holds `class
Object`, `role Role` and `class Class`, bootstrapped** (`Class` does
`Role`, both subclasses of `Object`, `Object` an instance of
`Class`), and every class and role a program declares is an instance
of one (D182); the metaobject protocol is step 28's, an API onto
that core, introspection at run time and never mutation (D183); no
`DEMOLISH` for now (D184); step 17 split (D185; `PLAN.md` has a
first cut, 17a classes, 17b roles, 17c representations). perl
5.42's `class` has none of it (claims `17-role` to `17-new`).
**The roles perl is built** (D186, Stevan's "port it", 2026-11-27;
`tools/perl-roles/`, whose `README.md` has the account): the branch
is blead's (5.43.10), and its roles stand on blead's rework of
classes since 5.42.0, so **`roles-5.42.0.patch` is four layers on
5.42.0's source**: blead's class layer (31 of 32 commits; not the one
that respells `Unrecognised`), three of blead's signature functions
**without `OP_MULTIPARAM`**, the eleven roles commits, and the port's
mending (among it two hunks of blead's that the roles commit carried,
put back: `lib/warnings.t` caught a deprecation now fatal "in 5.46").
`build.sh` builds it from the tarball into `/opt/perl-5.42-roles` and
checks it has roles; a `Devel::PatchPerl` plugin does the same for
perlbrew. Checked: the branch's `t/role/` and perl's `t/class/` pass,
perl's whole suite all but one test that fails on stock 5.42.0 here
too, Curly's oracle check all 1,950 golden tests with the roles perl
as the oracle, and of 1,101 claims about 5.42 all hold
but three (`role`, `:does`, and **one message**: a `method`'s
argument count counts `$self`, `17-method-count`, which Curly's
uncatchable fault for a wrong count hides). Two tests of the branch's
own fail there too, and are mended in the patch. **Not built by the
environment's setup script yet** (three minutes), and nothing runs it
(`CURLY_PERL_ROLES` when 17b does). **Step 17's proposal is begun**
(`PLAN.md`, step 17, "The proposal"): 17a in full, 17b and 17c in
outline; **T400 to T421** found writing it (`briefs/claims17.py`,
about 150 programs; a row marked `roles` runs under the roles perl,
and fails without it); the questions Q1 to Q8, each with a
recommendation, all taken by Stevan (**D170 to D177**). **Its
adversarial review found eight ways to be WRONG** (T422 to T437,
`briefs/step17-review/`, 80 programs, each a claims row): all from
one fact, **a class is a package**, so a bare `helper()` in a method
is `P::helper`, a method named `floor` is never installed, a `my
method` hides a builtin, a method of a class's name hides the class,
`new` copies each value at its field's turn and runs code the walks
must see, `SUPER::` is the written class's parent. **D178**, the
builder's defaults on it, **Stevan confirmed (2026-11-27)**. **He
paused the step that day** (perl's class system is in places badly
designed, and he wants Curly stricter than it rather than repeating
it), **D179 recording what of perl's class is not wanted** (from T400
to T437), most of it refused already, and **then answered D179's two
open items, D187**: a `:param` given twice to `new` is a fault, found
before any of the construction runs with the odd count, the unknown
name and the missing one (T403); the construction order stays perl's
two passes for 17a (T400, T427), to be taken up again at 17c with the
construction protocol (D180). **Step 17 is no longer paused, and 17a is
built** (its paragraph follows). What it turns
on: **a method call reaches every method of its name** (the program
is one file, Q3); **construction is perl's two passes** (T400);
**a class's block holds declarations only** (T408, T411).
**Step 17a, classes, is built** (2026-11-27, by Fable 5.2, on D170 to D178 and D187; `docs/PLAN.md`, "17a, as built", has the account and the builder's defaults; `docs/LANGUAGE.md`, "Classes"; T440, T441). **`class NAME { ... }` and `class NAME :isa(PARENT) { ... }`** at the top level, under **`use experimental 'class';`** (D16's list now, one spelling), a block of declarations alone (D171): **`field $x`, `@a`, `%h`**, a default with `=`, and `//=` or `||=` for a `:param`; **`:param`, `:reader`, `:writer`**, each with a name in brackets or not, hard against its colon, once; **`method`**, with a signature or none, `$self` the object, read-only; **`my method`**, called `$self->&NAME(...)` below it; **`ADJUST`**. **`NAME->new(PAIRS)`** and `__CLASS__->new`, the pairs looked at before anything is made, an odd count, an unknown name, **a name twice (D187)** and a missing required one each a fault; **construction perl's two passes** (T400), each argument copied at its field's turn (T427). **`EXPR->NAME(ARGS)`**, the invocant worked out first and read at the call (T405, T429), dispatched by the object's class's table, the parent's where it has none; `$self->SUPER::NAME` the written class's parent (T431); `isa`, `ref`, `blessed`, `reftype`; an object a reference by D112 everywhere. **Every walk takes a method call as a call of every method of its name** (D172), `new` as a call of every default and `ADJUST` of its chain (and of every class below for `__CLASS__->new`), a reader as a read and a writer as a store (D178); **a field is a container** (D175): frozen by a loop, reached by `\`, captured by a closure, a scalar one a cell for the object's life (T432). Every refusal of D171 to D178 (`main::helper(...)` for a sub from a class, T422; the names a method or a class may not have, T423, T425, T426; `$self` and fields not declared again, T430). **In the compiler** `class`, `field`, a `method` on `Sub` (the readers and writers made by the parser as methods of one statement, `init` the fields' defaults), `methcall`, `new`, `curclass`, `isa`; the resolver numbers every class's functions after the named subs, a field a declaration of no function's (`owner` -1, its slot its place in an instance), and gives `targetsOf`, `newOf`, `isaOf`, `selfOf`, `fnClass`, `fieldOf`; every function of a class is an `rt_code_fn` handed the invocant's place as `self`; `genInit` and `genNew` write the fields and the constructor. **In the runtime** (`runtime/obj.c`) `RT_TAG_OBJ`, an instance a block of the collector's (its class, then its fields); a class an instance of `Class`; **the core, `Object`, `Role` and `Class`, bootstrapped (D182)** in the context, made by a program that declares a class; dispatch by number, and **the runtime still calls no generated code** (D83). **Tests**: 4000 to 4003 and the faults 4020 to 4068 from `t/models/obj.py`, 4004 by hand with perl's answers, 4005 a `new` test (a hash field's reader, D27), 4006 objects in cycles under a cap of 8 MB, 4007 construction nested 500 deep, 4100 to 4221 refusals from a table (`briefs/step17a-refusals.py`), 4008, 4009 and 4070 by hand from the breakages, `runtime/tests/obj.c`; the four refusals of earlier steps that named step 17 have their new messages (1925, 1927, 2118, 3505); the oracle's reading rule learned hash fields and methods (75 fixtures). **2,354 golden tests, 165 unit tests, 1,385 statements about perl** (`claims.py` now counts a row it could not run, a `roles` row with no roles perl, apart from one that differs). **Broken on purpose** (`briefs/step17a-mutations.py`, the runtime and every pass of the compiler): 88 of 98 caught the first time, nine holes closed (4008, 4009, 4070, the refusals 4214 to 4218), one breakage nothing can see (an `ADJUST` block's label), changed for one that shows; run again whole with three more breakages, 101 of 101. **T441, found finishing the step after the build's commit**: `$o isa A - 1` printed `0`, and `$o isa A < 2` and `2 < $o isa A` ran, where perl compiles none (T52, this step's own trap, which only `SURFACE.md` had): an operator that binds tighter than `isa`, or a comparison of the row below, is refused after `isa NAME`, and an unbracketed `isa` on the right of such a comparison (4219 to 4221). **The census** (`make census`, sorted): of the 124 probes that waited for step 17, 7 SAME, 73 refused by design for D19 and 24 for D16 (they spell the pragma `use feature 'class'`; rewritten by hand, 15 of them print what perl prints, and none differs), 15 open; **1,307 SAME, 178 LOUD, 1,141 REFUSED (280 for a later step, 861 open), 4 UNJUDGED, of 2,630 run, 2,950 by design, no WRONG**, no probe left SAME. Green under gcc, clang, and UBSan with ASan. Doubtful or left: the defaults in "17a, as built" are Stevan's to overturn; D172 and one name a field for every instance are blunt; `use feature 'class'` as a second spelling is his to take or leave; not yet run on Stevan's Mac. **17a is built; next is 17b (roles), to be proposed in full and not started without Stevan.**
Not agreed: what the decisions leave to steps, listed at the end of
[`docs/DESIGN.md`](docs/DESIGN.md).

## Read first, in this order

1. [`docs/LANGUAGE.md`](docs/LANGUAGE.md): the language as it is, for
   someone writing programs in it.
2. [`docs/DESIGN.md`](docs/DESIGN.md): the language and implementation
   as agreed. **(open)** marks a later proposal that hasn't been
   confirmed; there are none yet.
3. [`docs/SURFACE.md`](docs/SURFACE.md): Perl, construct by construct:
   in, a fault, later, or cut.
   [`docs/DIFFERENCES.md`](docs/DIFFERENCES.md): where it differs from
   Perl, for a reader who knows Perl: by how Perlish what is lost is,
   how often it is met, and where (D103). It decides nothing, and
   `make test` holds it.
4. [`docs/PLAN.md`](docs/PLAN.md): the build order.
   [`docs/TRAPS.md`](docs/TRAPS.md): for the step in hand, the
   programs where the obvious implementation is WRONG.
5. [`docs/DECISIONS.md`](docs/DECISIONS.md): why, and what was turned
   down. Check it before "improving" something; it may have been
   decided against.
6. [`docs/BACKGROUND.md`](docs/BACKGROUND.md): the five projects this
   learned from, and what is parked. Optional.

The process is the workbench's: `docs/PROCESS.md` and `docs/MODELS.md`
in `pmmc-labs/esoteric-language-workbench`.

## Working rules

- **The core rule (D2) is the design.** Before accepting a construct,
  ask what perl does with it. If the language would do anything else,
  it refuses or faults. A change that gives a Perl program a new
  meaning is a proposal that says so in its first line.
- **Never WRONG.** A program that runs, doesn't fault, and prints what
  perl doesn't is a bug, whatever else is true. Fix it by agreeing
  with perl, or faulting, or refusing, in that order of preference. A
  refusal has a message that names what was refused.
- **Aggressively simple.** When a feature needs machinery, say so and
  offer to cut it. Cutting is always allowed here.
- **Propose before building** any change to semantics, a construct
  moved between In, Fault, Later and Cut in `SURFACE.md`, a builtin,
  or anything marked (open). Give options and a recommendation. Record
  the outcome in `docs/DECISIONS.md` (who decided, why, what was
  rejected) and update `docs/DESIGN.md` and `docs/SURFACE.md`.
- **perl is the oracle, and memory isn't.** Never write what perl does
  from memory, in a test, a decision or a document: run perl 5.42 and
  paste. (perl5-son recorded being wrong from memory twice in one fix;
  this design's first draft had `2 ** 62` as an exact integer, and
  perl prints `4.61168601842739e+18`.)
- **A proposal for a large step is reviewed adversarially before
  it's built**: a reader who didn't write it, given the proposal and
  perl, asked to find a program that would run, not fault, and differ.
  What it finds goes into `docs/TRAPS.md` with the program and perl's
  output, and into the step as a test.
- **Expected output never comes from the compiler** (D7). A `same`
  test's comes from perl; a `fault` or `refused` test's is worked out
  by hand; a model writes the edges. When a model's output moves,
  rerun the model; don't patch the file.
- **Make a check fail on purpose before trusting it.** A new check,
  a new kind of test, a new script: break what it guards and see it
  go red. (perl5-son's harness once reported 986 of 986 clean when
  857 were, because a loop ate its own input.)
- **Tests run programs.** A check that reads the tree or the C and
  never runs the binary proves nothing about what a program prints.
- Keep a working compiler with passing tests at the end of every step
  (Ghuloum). Each step adds golden tests.
- **Examples bend to the language** (D8). A port of a Perl program
  will want something that was cut; change the port.
- When a construct or builtin is added or changes, update
  `docs/LANGUAGE.md` (no tables there) and its row in
  `docs/SURFACE.md`.
- **When what a Perl programmer would notice changes, move the rows
  of `docs/DIFFERENCES.md`** (D103): a construct taken in loses its
  row, one cut or faulted gains one, rated by Feel, Met and Where,
  with a program in "Run for this file" when it is one a reader will
  meet. Every new decision is cited there or listed as saying
  nothing; `t/checks.py differences` fails until it is. A step's
  proposal says how it moves the file, as it says how it moves the
  census. The ratings are a judgement: say so when one is a guess.
- When editing with scripts, assert that each replacement matched.
- Test timing uses a virtual clock; real time is never used in tests.
- Update the Status section above as steps land. It is the only
  handoff: there is no `docs/plans/`, and a plan that isn't a step in
  `PLAN.md` or a `Dn` doesn't exist.
- A commit that touches the implementation names its decision or plan
  step in the subject (D9; `make hooks` installs the check).
- At the start of a step, compare the step's **Size** line with your
  own model, by the workbench's `docs/MODELS.md`, and say so if they
  don't match.

## Code style

- TypeScript that Node runs as it is: only erasable syntax (no enums,
  no parameter properties, no namespaces).
- The compiler is plain functions over plain data: tree nodes are
  objects with a `kind`, lists are arrays, and nothing is mutated
  after the pass that made it. One file per pass. No class
  hierarchies. (If the compiler is ever ported to the language, this
  is the shape that ports; nothing depends on that.)
- **One table of names** (`compiler/src/names.ts`): keywords, builtins,
  their argument shapes and contexts. No pass switches on a source
  string that isn't in it.
- An error is a diagnostic with a position, raised where it's found.
  It is never a node in the tree.
- The generated C is one statement per operation, each result in a
  temporary (D31). C doesn't order a call's arguments: never pass a
  variable and a call that sets it in the same argument list, and
  never two arguments that can fault. A C compiler takes more than
  proportionally longer over one long function (gcc at `-O1`, 36
  seconds for ten thousand statements): the driver compiles the
  program's C at `-O0` and the runtime at `-O1`, and a model keeps a
  program to about three thousand statements. The cloud machine's `cc` is gcc
  and the Mac's is clang: run the suite under both, and `make
  sanitize`, before calling a runtime change done. A left shift of a
  negative value is undefined before C23. (All three are the
  workbench's findings, each from a bug.)
- The runtime has no global state: one context, first argument of
  everything (D28).
- Every runtime operator checks its operands' tags and faults by name.
  No operator trusts the compiler until types (step 26) give it a
  reason to.
- The passes walk the tree by recursion, so an expression some
  thousands of terms long or brackets deep stops the compiler (exit 2,
  with a message). A pass that must take more becomes a loop.
- Comments explain why, not what.

## Toolchain

- Node 22.18 or later, and a C compiler as `cc`; clang as well.
- **perl 5.42**, as `CURLY_PERL` (default `perl`). The checks fail
  without it; they don't skip, and `make doctor` says what is wrong.
  The cloud machine's own perl is 5.38.2. 5.42 comes from the
  environment's setup script, built from cpan.org's source (reachable;
  no network change needed) into `/opt/perl-5.42`, with
  `CURLY_PERL=/opt/perl-5.42/bin/perl` set on the environment:

      if [ ! -x /opt/perl-5.42/bin/perl ]; then
        cd /tmp
        curl -fsSLO https://www.cpan.org/src/5.0/perl-5.42.0.tar.gz
        echo "e093ef184d7f9a1b9797e2465296f55510adb6dab8842b0c3ed53329663096dc  perl-5.42.0.tar.gz" | sha256sum -c -
        tar xzf perl-5.42.0.tar.gz
        cd perl-5.42.0
        ./Configure -des -Dprefix=/opt/perl-5.42 -Dman1dir=none -Dman3dir=none
        make -j"$(nproc)"
        make install
      fi

  It runs at the start of a session, and step 0 found it done: the
  download at 17:42:29, `Configure` finished by 17:42:59, perl built
  by 17:43:25 and installed by 17:44:05, so about a minute and forty
  seconds on four cores before the session can work. `perl -V:ivsize
  -V:nvsize` gives 8 and 8. The same script installs
  `libclang-rt-18-dev`, clang's sanitizer runtime, for `make
  sanitize`. On a Mac, any perl 5.42 will do (perlbrew, plenv, or the
  script above with another prefix), named by `CURLY_PERL`.
- **The roles perl** (D181, D186), for a program with a role in it
  and nothing else: `tools/perl-roles/build.sh [PREFIX]` (default
  `/opt/perl-5.42-roles`), about three minutes, or perlbrew with the
  plugin (`tools/perl-roles/README.md`). Nothing runs it yet; 17b
  names it `CURLY_PERL_ROLES`.
- Python 3 for `t/checks.py` and the models.
- `make doctor` checks the setup, and `t/run.sh t/000-say.pl` should
  end `1 tests, 0 failed`.

## Layout

| Path | |
|---|---|
| `bin/curlyc.ts` | The driver: `curlyc -o out file.pl` |
| `compiler/src/` | One file per pass, and `format.ts`, a format's conversions (step 16b): `lexer.ts`, `parser.ts`, `resolver.ts`, `checker.ts`, `codegen.ts`; `ast.ts`, the tree; `shapes.ts`, what is list-shaped and which subs give a list (D18), shared by three passes; `names.ts`, the one table of names: statements, builtins, pragmas, operators (D29); `errors.ts` |
| `compiler/tests/` | Unit tests, per pass |
| `runtime/` | `rt.h`, `rt.c`; `sort.c`, perl's merge sort ported, a file of its own for its origin and its licence (D82), which rt.c includes; `hash.c`, the hash table (step 12a), which rt.c includes too; `ref.c`, references (steps 13a and 13c, the cells of 13c too, and step 14's subs' references), the same; `unwind.c`, `die` and `try` (step 15), the same; `obj.c`, classes, objects and the core (step 17a), the same; `format.c`, `sprintf`, and `strfn.c`, `ucfirst` to `chop` (step 16), the same; `num.c`, the numeric builtins, the bit operators, perl's drand48 and the clock (step 22), the same; `tests/`, C programs that call the runtime directly, each run by `rt.test.ts` (`collect.c` is the collector's, `deep.c` the limit on recursion's, `arrays.c` arrays, the freeze and a foreach's own, `sortm.c` the sort machine, held to perl, `hash.c` the hash table, `ref.c` references, the cells of scalars and the collector's walk, `unwind.c` what a `die` puts back, `format.c` the 2^31 limit of a format, `code.c` subs' references, closures and the freeze for good, `obj.c` dispatch, the core, instances under the collector and the constructor's pairs) |
| `t/` | Golden tests `NNN-name.pl` and `.expected`; `census.py` and `census/`, other people's probes and their verdicts (step 11b); `run.sh`; `knobs.sh`, what every test assumes of the runtime; `checks.py`; `checks/`, the oracle check's own tests; `oracle/Warned.pm`, which marks perl's own warnings for `dies` and `warns` tests (step 15); `harness/`, the test runner's own; `models/` (`arith`, `num`, `str`, `bool`, `var`, `loop`, `sub`, `list`, `each`, `ret`, `it`, `sort`, `interp`, `hash`, `ref`, `whole`, `sref`, `qref`, `clo`, `obj`, `die`, `quote`, `fmt`, `strfn`, `numfn`, and `merge`, perl's merge sort as a generator, which holds itself to perl) |
| `docs/` | The documents above; `PROCESS.md`, `MODELS.md` and `REPORT.md`, the workbench's; `briefs/`, with `claims.py` (every statement about perl, as a program, which reads `claims16.py`, `claims13d.py`, `claims14.py`, `claims17.py`, `claimscensus.py`, `claims22.py` and `claims24.py`, the last the perl side of `examples/BENDS.md`), `step1-review/` (a reviewer's model of step 1's language, and the scripts that ran the compiler against it), `step2-*`, `step3-strings-as-numbers.py`, `step4-comparisons.py` and `step5-increments.py` (the evidence for those steps' rules), `step3-mutations.py` to `step8-mutations.py`, `step9a-mutations.py`, `step9b-mutations.py`, `step10a-mutations.py`, `step10b-mutations.py`, `step10c-mutations.py`, `step11a-mutations.py`, `step12a-mutations.py`, `step12b-mutations.py`, `step13a-mutations.py`, `step13b-mutations.py`, `step13c-mutations.py`, `step13d-mutations.py`, `step14-mutations.py`, `step15-mutations.py`, `step16-mutations.py`, `step17a-mutations.py` and `step22-mutations.py` (the runtime, and from step 5 the compiler, broken on purpose; each is a record of its step and stops at a piece of text a later step has changed), `step8-names.py` and `step8-stack.c` (step 8's evidence for which names a sub may have, and for the limit on recursion), `step3-review/`, `step4-review/` and `step5-review/` (each reviewer's model, and the scripts that ran the compiler against it), `step7-review/` (the reviewer's prototype of the collector), `step8-review/`, `step9-review/` and `step10-review/` (the findings of those steps' reviews, with their programs), `step11a-review/` (the reviewer's model of where a variable in a string ends, the scripts that held it to perl, and `compiler.py`, which holds the compiler to both), `step11a-refusals.py`, `step12a-refusals.py`, `step12b-refusals.py`, `step13a-refusals.py`, `step13b-refusals.py`, `step13c-refusals.py`, `step13d-refusals.py`, `step14-refusals.py`, `step15-refusals.py`, `step16a-refusals.py`, `step17a-refusals.py`, `step16b-tests.py`, `step16c-tests.py` and `step22-tests.py` (the tables those steps' refusal tests are written from: the program, the place and the message, by hand), `step12-review/` (the findings of step 12's review, with its scripts and programs), `step16-review/` (step 16's), `step14-review/` (the programs of step 14's review), `step22-review/` (the findings of step 22's review), `step22-hexoct.py` (step 22's evidence for what `hex` and `oct` take, held to perl), and `step13d-review/` (the builder's evidence for where a reference in a string ends: `strings.py`, which holds the compiler to perl over generated strings, and its `outputs.txt`) |
| `examples/` | Step 24's programs, each `NAME.pl` and `NAME.expected`, a `same` test held to perl; `BENDS.md`, every refusal or fault the programs met and what was written instead, by decision, and the five refusals it would loosen |
| `exp/`, `tools/decisions/` | The workbench's: its experiments (`MODELS.md` cites them) and the decision-log browser |
| `docs/briefs/fuzz/` | The differential fuzzer: `gen.py`, `run.py`, `front.ts`, `reduce.py`, `breakages.py`, `refusals.py` (D246's and D247's refusal tests), and `README.md`, how to run it, what it found and its totals |
| `tools/perl-roles/` | The roles perl (D181, D186): `roles-5.42.0.patch`, `build.sh`, a `Devel::PatchPerl` plugin, and `README.md`, what the patch is made of and how it was checked |
| `docs/briefs/census-open/` | The census's open refusals read (2026-11-27): `classify.py`, each open refusal given a cause; `README.md`, the causes, the ranked list of what the language could take in, the LOUD probes and the new corpus; `docs/briefs/claimscensus.py`, its statements about perl, which `claims.py` reads |
| `t/census/import_more.py` | More probes for the census: perl 5.42.0's pods, pvm's other `.pl` files and PerlOnJava's unit tests (Test::More rewritten to `say`), perl5-son's and Chalk's other `.pl` files; each kept only when perl runs it in silence, prints, and prints the same under eight seeds |
| `runtime/more16d.c`, `runtime/cases16d.c` | Step 16d's runtime, which rt.c includes: `$#a = N`, `substr` of four, `scalar reverse`, `quotemeta`, and `uc`, `lc`, `ucfirst`, `lcfirst` by perl's own tables; `cases16d.c` is those tables, GENERATED from perl 5.42 by `docs/briefs/step16d-cases.py` (`--check` holds the file to perl) |
| `docs/briefs/claims16d.py`, `step16d-tests.py`, `step16d-cases.py`, `step16d-mutations.py`, `step16d-review/` | Step 16d's and the census's part's: its statements about perl (which `claims.py` reads); the tables its tests are written from (`same` programs, faults with their lines, refusals with their places); the case tables' generator; its breakages; and its reviews: the builder's, a separate pass with generators held to perl (`part1.py`, `part2.py`, `part3.py`), and the independent one's (`README.md`, its account; `reader/`, its differential driver `drive.py`, its cases by hand `hand_*.py` and its generators `gen_*.py`, and `tests.py`, the table tests 6260 on are written from) |
| `runtime/io.c` | Step 21a: stdin, `@ARGV`, `%ENV`, `exit` and `printf STDERR`, which rt.c includes after `format.c` |
| `t/models/io.py` | Step 21a's model: lines in every context, bytes and UTF-8, `eof`, `@ARGV`, `%ENV`, `exit`, the handles, and each fault's edge |
| `docs/briefs/claims21.py`, `step21-refusals.py`, `step21-mutations.py`, `step21-review/` | Step 21a's claims (a row may give perl stdin, `args` and `env`), its refusals' table, its breakages, and the two reviews: the builder's, `contexts.py`, with its first run, and a second reader's, `README.md` and `reader/` (a driver and ten files of cases) |
| `runtime/file.c` | Step 21b: files and handles (`open`, `close`, a line and `eof` of a handle, `print` to one, `$!`, perl's errno, the files a collection closes), which rt.c includes after `io.c`; `runtime/tests/file.c` is its own test |
| `t/models/file.py` | Step 21b's model: a file is bytes and a handle a record; reading in every context, writing, handles as values, `open or die`, what a `die` exits with, the handle a message names, and each fault's edge |
| `docs/briefs/step21b-refusals.py`, `step21b-mutations.py`, `step21b-review/` | Step 21b's refusals' table, its breakages, and its review: `errno.py` (perl's errno over every golden test perl runs, D272) and `hunt.py` (programs by rule and by chance, held to perl in directories of their own); and the independent review, `INDEPENDENT.md` and `reader/` (a driver that compares the files a run leaves too, and ten files of cases) |
| `build/` | Output (ignored) |

`docs/PLAN.md` has what is still to come: `lib/`, `examples/`.

## Commands

- `make test`: the unit tests, the golden tests, then the mechanical
  checks (`t/checks.py`), which ask perl. About six minutes on four
  cores: the golden tests under the stress knob, and the oracle running
  perl eight times over each test.
- `make unit`, `make golden`, `make checks`: one at a time.
  `t/run.sh t/000-say.pl` runs one golden test; `JOBS=1` runs them one
  at a time.
- `make oracle`: writes each `same` and `dies` test's `.expected` from
  perl. That is how such a file is made; never by hand, and never from
  the compiler. It writes nothing for a test perl warns on or whose
  output moves with the hash seed.
- `make doctor`: each tool's version, and a failure for a perl that
  isn't 5.42 with 64-bit integers and doubles.
- `make golden-clang`: the golden tests with clang as the C compiler.
  `make sanitize`: with UBSan and ASan, every finding fatal. Neither
  is part of `make test`. `CURLY_CC=clang make unit` does the same for
  the runtime's own tests.
- `make models` reruns every model and writes its files;
  `make commits` checks the subjects since origin/main; `make hooks`
  installs the commit-msg hook.
- `make check`: `tsc --noEmit` (`npm install` once, for it).
- `python3 docs/briefs/claims.py`: every statement the documents make
  about perl, rerun. Not part of `make test`.
- `make decisions`: `build/decisions-curly.html`, a browser of the
  decision log.
- `node bin/curlyc.ts -o out file.pl`: compile and link. It writes
  `out.c` and `out.rt.o` (the runtime, compiled) next to `out`. Exit codes: 0 ok; 1 a refusal, `FILE:LINE:COL:
  message` on stderr and no binary; 2 usage, the toolchain, or a file
  it can't read or write; a fault in the compiler itself is `curlyc:
  internal error: ...` with Node's stack, and 2.
- `python3 t/checks.py differences`: `docs/DIFFERENCES.md` alone, its
  programs run under perl and the compiler; part of `make checks`.
- `make census`: every probe of `t/census/run/`, compiled, run and held to
  perl, and `t/census/census.json` written. About two minutes, and not
  part of `make test`, which checks the file. `python3 t/census.py --sort`
  also moves a probe refused by design to `by-design/`; `python3
  t/census.py NAME` judges one probe and writes nothing.
- Environment: `CURLY_PERL`, the oracle (default `perl`); `CURLY_CC`,
  the C compiler (default `cc`); `TIMEOUT`, the seconds a golden test
  may run (default 60); `JOBS`. A compiled program reads three, the
  collector's knobs: `CURLY_GC_STRESS`, `CURLY_GC_POISON` and
  `CURLY_HEAP_CAP` (D63), which `t/knobs.sh` sets for every test, and
  since step 22 `CURLY_TIME`, the virtual clock (D206), which it sets too.
  `CURLY_RT_OBJ`, a path: the driver links the runtime compiled there,
  compiling it there first if it is not, instead of compiling it next to
  each program (the test scripts set it for a run, and remove it).

A compiled program prints to stdout and exits 0. A fault is `fault:
MESSAGE at FILE line N.` on stderr and exit 1, after whatever stdout
had. An uncaught `die` is its message on stderr and exit 255. The
golden tests check stdout and stderr together, plus `exit: N` when the
status isn't 0.
