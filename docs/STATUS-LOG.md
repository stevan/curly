# Status log

This is the per-step Status log that was in `CLAUDE.md`, moved here verbatim on 2026-11-29 (D322). It is not auto-loaded; `CLAUDE.md` keeps the current state and the pointer to the next step.

**Steps 0 to 16 of [`docs/PLAN.md`](docs/PLAN.md) are done (16d and what the census's reading asked for with them), 17a, 19 (matching; 20, substitution, is not), 21a and 21b, and 22a to 22c** (the end of this section has them)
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
**Stevan's Mac ran `make test`, `make sanitize` and `make census` green on 389ca0e (2026-11-28)**: 17a, 16d, 22a to 22c, the examples and the fuzzer's fixes in it; and all three green again on 46cf5a1 (2026-11-28), steps 21 and 19 and `make exe` in it. Two things it found first: a program needs 8176 KB of stack and not 8 MB (macOS's default is 8176 KB, and a program run from a plain shell stopped before it started; the tests had not seen it, since Apple's make raises the limit for what it runs, so `t/run.sh` sets `ulimit -s 8176` for every test now), and `sin`, `cos`, `exp`, `log` and `atan2` differ from glibc's in the fifteenth digit (4401 prints ten). **T351, found on Stevan's Mac**: a reference used as a count is its address to perl, a few billion on a Mac, so a fault test's `"a" x $r` or `1 .. $r` had perl build gigabytes there (1872 and 1874 ask for nothing now; every such test was read as if the address were 5,000,000,000). **T131 is the one to remember**: where the language faults perl may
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
**A differential fuzzer across the features is built, and ran overnight** (2026-11-27 and 28, by Fable 5.2 under Stevan's standing instruction; `docs/briefs/fuzz/README.md` has the account; branch `fuzz`). **`docs/briefs/fuzz/`**: `gen.py` writes whole programs from a seed, across every feature of steps 0 to 16 and 14, leaning on what has found WRONGs before (a name a statement has used chosen again, assignments and steps inside expressions, fourteen templates of known meeting places, a third of the programs dense, an eighth about context alone); `run.py` compiles them in one Node process a worker (`front.ts`), refusals and faults counted by message and the statement they name taken out and asked again, each run judged by `t/census.py`'s judge against perl under two seeds, WARNS a finding; `reduce.py` makes a find small; `breakages.py` breaks the compiler and runtime three ways (an operand order, a slice off by one, a late read made early) and the fuzzer saw each, in 70, 2 and 91 programs. **It found four traps, each fixed** (two as WRONGs, T602 and T603; T600 as a WARNS; T601 by hand beside it): **T600** and **T601**, a sub called for nothing works its value out for nothing to perl, so a range it gives back is a flip-flop, `(LIST) x N` and `reverse` work on one value, a sort is skipped and a call among them is for nothing too: **D245**, the sort skipped (codegen's `genVoid`) and the other three a fault (`shapes.ts`, `voidOneValue`); **T602**, an index or key of a chain that frees the container before it, `$v->{f()}` with `f` assigning `$v`, where perl reads a freed container or dies: **D246**, refused (`checker.ts`, `checkHops`); **T603**, a list repeated by 1, or by a count perl folds to 1, in a branch of `? :` or after `&&`, `||` or `//`, where perl 5.42 folds the repeat away and loses its place (garbage, or all its memory): **D247**, refused. Tests 5700 to 5705 and 5720 to 5739 (`docs/briefs/fuzz/refusals.py`), claims in `docs/briefs/claimsfuzz.py`. D245 to D247 are the builder's defaults, Stevan's to overturn. **Totals**: about 9,040 programs and 63,975 runs held to perl (a program is run again after each repair, about seven times): 6,567 SAME, 56,946 LOUD, 451 UNJUDGED (perl out of memory, not ending, or running away), 5 WRONG (two real, three the judge's own, since mended: perl stopped before it wrote what the program had) and 4 WARNS (three T600, one perl's `Deep recursion`, D67); 6,380 of 8,200 programs refused as first written. A second run on fresh seeds with every fix in (2,300 programs, an hour) found nothing, and every kept find was run again: refused, a fault, or the judge's. **The rate was 37 programs a minute at best**, two workers on a machine others were loading, so the run was nine thousand programs, not the thirty thousand asked for or the hundreds of thousands hoped for. **What it does not cover** is in its README, and the plainest of it: nine runs in ten end in a fault and are checked only up to it, so it finds a program that prints what perl does not and cannot see a fault or refusal stricter than it need be; nothing of step 17a on; an hour with nothing says the easy finds are gone, not that none is left. **Extended across the features since 17a** (2026-11-28, branch `fuzz2`; the README's "The second run"): a typed generator, `typed.py`, five seeds in eight, keeps to the faults by construction and writes classes (fields of every kind, `:param` defaults, readers, writers, `ADJUST`, `:isa` chains, `SUPER::`, `->&`, objects in containers and closures, a field that is a file handle), 16d's statements, step 22's functions and bit operators, step 19's matches, and step 21's stdin, `@ARGV`, `%ENV`, `exit` and files; the context programs give back `/g` matches, lines of stdin and of files, and methods' values; `run.py` runs each program in directories of its own with its stdin, arguments and environment, compares the files left, and runs the binary under the knobs and without them (CRASH for a difference, `internal:` or a signal). **The fraction of runs compared whole went from 10 per cent to 30, and of programs SAME at their first run from about 2 in 10 to 5 in 10** (the typed generator alone: 74 per cent of runs, 99.5 per cent of programs); 150 to 400 programs a minute. Twelve breakages, nine new (an invocant read early, field order, `ADJUST` order, T700's watermark, a writer's value, a `/g` list, `say` to a handle, `$#a = N`, a file's lines), each seen, one only after a template was added. **30,400 programs, 97,672 runs: two WRONGs, both fixed** (the builder's defaults): **T780**, `[ ]` and `{ }` read a variable among their items late, as a list does, and D76's walk did not see them, a WRONG since 13a (**D320**, refused; 7400 to 7403); **T781**, an empty method with no signature is the object to perl where a list is wanted (**D321**, a fault there; 7404, 7405). The last 24,000 programs found nothing.
**Step 16d, and what the census's reading asked for, are built** (2026-11-27, branch `step-16d` from `census-read`, by Fable 5.2 under Stevan's standing instruction; D250 to D262, the builder's recommendations, his to overturn; `docs/PLAN.md`, step 16, "What the census's reading asked for", "16d" and their account "as built"; T660 to T672; `briefs/claims16d.py`, 84 rows). **The census's part**: `scalar @a`, `scalar %h`, `scalar $r->@*` without brackets, an operator that binds tighter after them refused (D250); **`$#a = N;`**, and through a reference, a statement with `=`, a fault below -1 (T660), a change for D76, D77 and the freeze (D251); **`undef $x;`**, `undef @a;`, `undef %h;`, an element, through a reference: the assignment it is, a statement, a slice refused (T661, D252); **`do { } while TEST;`** and `until`, the block first, no `last` or `next` with no label in it, no label on it (T64, T662), a `my` or a `die` in its test refused (T663: perl loops for ever) (D253, amending D58); and, asked for by the examples track, **`EXPR or die LIST;`**, `or return`, `or last`, `or next`, `and` likewise, `STATEMENT unless EXPR` written the other way round, a `my` on the left the statement's, a list assignment on the left refused (T670) (D260, amending D56 and D146); **`sort(LIST)`** with the bracket hard against the word, every bare refusal holding inside (T671) (D262, amending D89); and D150's message ending in a newline through a concatenation or a `sprintf`'s literal format (D261). **16d**: **`substr($s, O, L, R);`** a statement on a scalar variable, lvalue `substr` cut (D254); **POD**, `__END__`, `__DATA__` where a statement may begin (T666: `=cut` alone begins POD; T667: a `# line` in POD counts, refused), **`__LINE__`** the token's line (T665), **`__FILE__`** the path (D255); **the case escapes** `\U \L \Q \E \u \l`, a plain subset (a run in a run refused, `\F` refused), and `quotemeta` (D256); **`uc`, `lc`, `ucfirst`, `lcfirst`, `quotemeta` past ASCII by perl's own tables**, generated from perl 5.42 into `runtime/cases16d.c` by `briefs/step16d-cases.py`, every character checked against perl, `uc` of two U+0345 together a fault (T664) (D257); **`scalar reverse LIST`**, an empty list a fault (T672: perl reverses `$_`), `reverse` by context still refused (D258). **D259, overturning D81's note and Stevan's to veto**: a loop over one range freezes nothing its ends name, D77 and D166 do not hold for it, since perl works the ends out once (T668, T669, T172): `for my $i (0 .. $#a) { $a[$i] = ...; push @a, ... }` runs as perl runs it. **The review was the builder's own** (no second agent could be spawned there): generators held to perl in `briefs/step16d-review/` (part 1: 600 programs; part 2: every character's case mapping, 200 escape strings, 60 `substr` programs; part 3: 200 loops), no WRONG. **In the runtime** `runtime/more16d.c` and the generated `cases16d.c`, which rt.c includes. **Tests**: 6000 to 6006 `same`, 6020 to 6034 faults, 6050 to 6098 refusals (the census's part); 6100 to 6106, 6130 to 6143, 6160 to 6178 (16d); 6200 to 6202, 6220 to 6224, 6250 to 6252 (the lone range); all from `briefs/step16d-tests.py`; 768, 2146, 209, 2636, 2820, 2821, 3109, 3110, 3537, 762, 868 and 972 moved kind (refusals or faults then, perl's answers now), 110, 158 and 159 with the `str` model; the oracle's reading rule takes `undef %h` (two fixtures); **2,293 golden tests**. **Broken on purpose** (`briefs/step16d-mutations.py`): 64 breakages of the runtime and every pass, 60 caught the first time; four holes closed (6097, 6098, and new lines in 6103 and 6200: a concatenation over two lines that ends in no newline, `$#{$r} = N` making a scalar the loop names, `__LINE__` in an expression over two lines, a lone range under a plus), and all 64 caught on the second run. **The census** (from census-read's 1,363 SAME, 181 LOUD, 720 REFUSED, 655 later and 65 open, of 2,268 run): **1,415 SAME, 170 LOUD, 668 REFUSED (639 later, 29 open), 4 UNJUDGED, of 2,257 run, 3,627 by design, no WRONG**, no probe left SAME; of the 85 LOUD probes that were the freeze, 12 are SAME now and 73 stay LOUD: they walk the array itself (`for my $x (@a) { $a[0] = 7 }`), which the reading had counted as the range's. **Its independent review** (2026-11-28, a second reader with a differential driver of its own, `briefs/step16d-review/reader/`, 9,872 programs by hand and from generators, on the tree with the fixes 4,933 SAME, 930 LOUD, 3,710 refused, 293 perl does not compile, no WRONG; `briefs/step16d-review/README.md`, and `PLAN.md`, "What the independent review found") **found five ways to be WRONG, T673 to T677, each fixed**: `uc` of a U+0345 before a combining mark, where perl moves the capital iota past every mark (a fault now, the marks perl's own, in `cases16d.c`; D257 amended); a `\u` or `\l` first in a run, which perl ends with the run but for `\L\u` and `\U\l` (as perl has it now, `\E` hard after one refused; D256 amended); `$#a = N or die`, where perl warns `Found = in conditional` (refused; D251 amended); POD after the block of a `do`, `map`, `grep` or `sort` and in a `for`'s brackets, and `=_x`, none of which perl compiles (refused; D255 amended). What stood: D259 over 1,347 programs, D260 but for that over 2,249, D261 over 952, D250, D258 and D262 over 2,043. Tests 6260 to 6273 (`reader/tests.py`); twelve more claims; **2,307 golden tests**; nine breakages of the fixes added to `step16d-mutations.py`, each caught; the census unchanged (1,415 SAME, 170 LOUD, 668 REFUSED, 4 UNJUDGED, of 2,257 run, no WRONG). Doubtful or left: D259 is Stevan's to veto; `do { }` as a value, `exists`/`delete` of an array's element and a bare `shift` are not taken, as asked; `\F` is cut; `quotemeta` came in as a word with `\Q`; the parts share one build commit, after their proposal's. **Merged into main with 17a** (2026-11-28; main had the census's reading, the examples and the fuzzer's D245 to D247 by then): the lexer takes `__END__` after a whole name is read (`A::B`) and before a name's place, so a method named `__END__` is refused; the reason row for `blessed` stays out and `\N{...}`'s is D43's; 70 programs of 16d's constructs in a method, on a field and on an object, and beside D245 to D247, were run beside perl: 49 the same, 14 refused, 7 a fault, **no WRONG** (`$self` is read-only to `undef` and `substr` of four, D175; `uc`, `quotemeta`, a case escape and `scalar reverse` of an object are D112's fault; `$#a = N` on a field a loop is over is the freeze's; `undef $v`, `undef @a` and `$#{ $v } = N` in an index are changes to D246); **2,515 golden tests and 54 examples, 165 unit tests, 1,568 statements about perl** (20 of them `roles` rows, not run here); every probe of `by-design/` was compiled again, and the seven the language now takes (five since steps 13d and 16c, two for 16d's `sort(...)` and D259) moved back to `run/`, each SAME; the census **1,430 SAME, 170 LOUD, 548 REFUSED (515 later, 33 open), 4 UNJUDGED, of 2,152 run, 3,732 by design, no WRONG**, no probe left either side's SAME; green under gcc, clang, and UBSan with ASan.
**Step 22, numbers and time, is built: 22a to 22c** (2026-11-27, by Fable 5.2 in a worktree of its own, branch `step-22` from 41a9025, beside step 17a; D200 to D208, the builder's recommendations under Stevan's standing instruction; `docs/PLAN.md`, step 22, has the proposal, its review and "22, as built"; `docs/LANGUAGE.md`, "Numbers and time"; T470 to T489; `briefs/claims22.py`, 86 rows). **22a**: `int`, `abs`, `sqrt`, `sin`, `cos`, `exp`, `log`, `hex`, `oct`, named unary operators (D41), and `atan2(Y, X)` in brackets. **`int` and `abs` give an Int where perl gives an integer** (D201: `int(1e17)` is `100000000000000000`, `int(-2**63)` stays a float, T470; `abs` of an integral Num is the Int, of a string with a point the Num, T471, T487), a fault where perl's integer is unsigned (`int(9.3e18)`, `abs(-2**63)`). The float functions are the C library's (D202): `sqrt` below zero and `log` of zero or below fault (perl dies, T481), an underflow is noted for D151 (T472), and **a negative zero to `atan2`, and a minus-zero string to any of the six, fault** (T79, T484). **`hex` and `oct` take exactly what perl takes in silence** (D203, T473: `briefs/step22-hexoct.py` holds the rule to perl over 204,205 strings), its silent stops (`oct("755 ")`) and anything past 32 bits faults. **22b**: `& | ^ ~ << >>` and `&= |= ^= <<= >>=`, numeric as under `use v5.42` (D204): each operand a whole number by `substr`'s rule, as its 64 bits; **perl's unsigned answer, a fault from 2^63** (`~5`, `-1 | 0`, `1 << 63`, T474), so `~` of a number not below zero always faults; a negative shift count the other way, 64 or more 0 (T476); undef is 0 on the left of `|=` and `^=` alone (T477); `&.` and its kin cut by name (T46); **a numeric comparison without brackets as an operand of `&`, `|` or `^` refused** (D208, T489, the review's: perl warns unless it folds); the file-handle guess takes `~` and `<<` after `say $x` and after `atan2(` (T478). **22c**: **`rand` and `srand` are perl's drand48, ported** (D205, T480: a seeded program prints perl's numbers on every machine); `srand`'s argument an Int of 0 or more, a whole Num below 10^15 or digits alone, its value that number or `0 but true` (T479); both bare where an expression ends or before an operator that cannot begin a value (T485, T488), both statements. **`time`, and the virtual clock** (D206): a fourth knob every program reads, **`CURLY_TIME`**, which `t/knobs.sh` sets to 1800000000, so no test sees the real clock (the census runs under it too). D53 folds the new builtins and operators, not `rand`, `srand`, `time` (T482). **Left as 22d** (D200): `localtime`, `gmtime`, `sleep`, `times`, `use integer`, `ceil`, `floor`. **In the runtime** `runtime/num.c`, which `rt.c` includes, and three words of the context; **in the compiler** rows of `names.ts` (a named unary operator's `bare`, `effect` and `volatile`, the `term` kind), five rows of perlop's table live, no new node. **The review** (`briefs/step22-review/FINDINGS.md`, a separate Claude Code process, since this session could spawn no agent) found one WRONG in the text (T487, which the build had already met) and the precedence warning (T489); D208 answers its nine findings. Tests: 4400 to 4402, 4500, 4501 and 4600 from `t/models/numfn.py`, 4601 and 4602 `new` tests of the clock, 4603 by hand, the faults 4440 to 4477, 4540 to 4558, 4640 to 4655 and the refusals 4660 to 4697 from `briefs/step22-tests.py`; 2656's message moved (`<<` after a value is the shift now); **2,292 golden tests, 160 unit tests, 1,445 statements about perl** on this branch. **Broken on purpose** (`briefs/step22-mutations.py`): 73 of 77 caught the first time, one hole closed (perl does not fold `rand`, 4603), two breakages nothing can see; the second run 75 of 77. **The census** (sorted): of the 37 probes that waited for step 22, 18 SAME, 1 LOUD, 7 wait for 22d, the seven `srand` probes moved back from `by-design/` (two SAME, five D55); **1,323 SAME, 182 LOUD, 1,212 REFUSED (402 for a later step, 810 open), 4 UNJUDGED, of 2,721 run, 2,859 by design, no WRONG**, no probe left SAME. Doubtful or left: the float functions print the C library's digits, not yet run on the Mac, whose library also sets no errno (D151 rests on the subnormal test there); 22d. **Merged into main with 17a** (2026-11-28; main had 16d, the census's reading, the examples and the fuzzer's D245 to D247 by then): the lexer has `term` beside `curclass` for what an operator follows; the parser refuses a comparison beside `isa` and then one as an operand of `&`, `|` or `^`; `'<<=' is not in the language yet` and its kin left the lexer's tests and the census's reasons, `bless` stays D19's and `use NAME` step 18's; `BY-DESIGN.tsv` is step 22's row where both sides had one, held to the files in `by-design/`, every one of which was compiled again and none compiles; 78 programs run beside perl (the functions and the bit operators handed an object, a reference or `$self`, in methods and on fields, `->&` beside `&`, `isa` beside `|`, `&`, `<<` and beside every named unary operator, 16d's constructs beside them, D245 to D247 beside them): 47 the same, 10 refused, 21 a fault, **no WRONG** (`1 << $o isa A` is `(1 << $o) isa A`, to perl too; `(7) x (1 << 0)` and `x int(1.5)` in a branch are D247's; `if ($x = 1 << 2)` D53's); **2,635 golden tests and 54 examples, 165 unit tests, 1,654 statements about perl** (20 of them `roles` rows, not run here); the census, sorted, twelve probes that waited for step 22 moved to `by-design/` behind `$|` (D22) and an assignment to what is not a variable (D56): **1,455 SAME, 175 LOUD, 494 REFUSED (460 later, 34 open), 4 UNJUDGED, of 2,128 run, 3,756 by design, no WRONG**, no probe left either side's SAME; green under gcc, clang, and UBSan with ASan.
**Step 21a, the outside but files, is built** (2026-11-27, by Fable 5.2 under Stevan's standing instruction, in the worktree `step-21` cut from 41a9025 beside 17a; `docs/PLAN.md`, step 21, has the proposal, the review, "21a, as built" and 21b and 21c in outline; `docs/LANGUAGE.md`, "The outside"; D210 to D221, the builder's recommendations; T500 to T516; `briefs/claims21.py`, 85 programs, whose rows may give perl stdin, arguments and an environment). **`<STDIN>`** is the next line or undef where one value is wanted and every line left where a list is, wherever an array is its count or its elements (D211, T508); each byte a character, or UTF-8 under `use open` with every malformation perl warns of, and a character cut short, which perl drops in silence, the fault `malformed UTF-8 read` (T502); **`while (my $l = <STDIN>)`** and `while ($x = <STDIN>)` tested with `defined`, every other loop shape perl rewrites refused, and `while (<STDIN>)` (D212, T501, T511); an element assigned a line refused when working it out reads or calls, perl reading the line into the element after (D213, T508); once a line is read, a `die`'s or `warn`'s message ends `, <STDIN> line N.` (T516, found by the review); **`eof(STDIN)`** only (D214); **`@ARGV`** an array and **`%ENV`** a read-only hash (`%ENV is read-only`), filled as the program starts, bytes as characters, `my` of either refused (D215, D216); **`exit`** a statement, a named unary operator's argument, the low eight bits, no `try` catches it (D217); **STDOUT** beside STDERR, and `printf` to either formats (D218), which mends **T500, a WRONG since the merge of 15b and 16b**: `printf STDERR` printed its format as text; `chomp(my $x = EXPR)` (D219). **D220: perl and the program see one environment in every check** (`PATH`, the knobs, the test's `# env:`; `t/run.sh` runs the program under `env -i`), and `t/oracle/Warned.pm` marks `exit`, closing two of "The checks themselves"'s items; D221: `finally` and `defer` stay refused. **In the runtime** `runtime/io.c` (`rt_readline`, `rt_list_add_lines`, `rt_eof_stdin`, `rt_argv`, `rt_environ`, `rt_exit`, `rt_printf_err`), `rt_run_args`, `RT_FROZEN_READONLY`, the lines read counted in the context. **Tests**: 4700 to 4716, 4719 and 4720 to 4733 from `t/models/io.py`, 4717 and 4718 by hand, the faults 4740 to 4766 from the model, 4800 to 4850 refusals from a table (`briefs/step21-refusals.py`); 2788, 2846 and 3144 are `same` tests now; three fixtures of the oracle (`dies-exits`, `same-env-machine`, `same-env-knob`). **The review** could not be a second agent's (none could be started), so it was the builder's own pass held to perl (`briefs/step21-review/contexts.py`, 74 places a readline stands, seven inputs, both `use open`s): 1,020 programs, one WRONG (T516), mended. **Broken on purpose** (`briefs/step21-mutations.py`, the runtime and every pass): 51 of 55 caught the first time, three holes closed (4719 and 4763 to 4766), one breakage nothing can see; run again whole, 54 of 55. **The census** (`make census`, sorted): 49 probes are SAME that were refused (45 at `%ENV`, `@ARGV` or `exit`, four of step 21's rows), 4 LOUD (three change `%ENV`, D216), 11 that stopped at `open` stop at `<$fh>` now, still 21b's, and 3 are refused by design (D211: `<DATA>` and a glob) and moved; **1,349 SAME, 182 LOUD, 1,195 REFUSED (435 for a later step, 760 open), 4 UNJUDGED, of 2,730 run, 2,850 by design, no WRONG**, no probe left SAME. Doubtful or left: no second reader looked at the proposal; a header cannot hold a byte past ASCII, so non-ASCII arguments and environment are held to perl by claims alone; `printf(STDOUT ...)` and `chop(my $x = ...)` refused where perl takes them; **21b and 21c are not built** (files, handles as values, `print {$fh}`, `$!`, a clean directory per run; file tests and directories): the next to take step 21 starts with 21b's proposal; not yet run on Stevan's Mac. **A second reader has reviewed 21a since** (2026-11-28, Fable 5.2 in a session of its own that did not build it; `briefs/step21-review/README.md`, with its driver and cases in `reader/`): 3,829 runs of about 2,400 programs beside perl, stdout, stderr and the exit status each compared, and **six ways to be WRONG, T517 to T522, all mended**: `exit - 1` and `exit-1`, which perl warns of as of `length - 5` (refused, T94's rule); a line assigned on the left of `&&` or `||`, which **`if (my $l = <STDIN>) { ... }` with no `else`** is to perl, and `unless` and the modifiers, where perl warns `Value of <HANDLE> construct can be "0"` (refused; with an `else` or an `elsif`, in an `elsif`'s test, in `? :`, under `!` and on the right of `&&` perl is silent and it stays in); a line read beside a constant test, `1 && <STDIN>`, `1 ? <STDIN> : 2`, which perl folds away and then reads the element first or tests a loop's line with `defined` (refused); **a sub that gives `<STDIN>` back, called for nothing, reads one line and not all** (agreed: a given list's items are built so, `addItem`'s `given`); `chomp(my $x = EXPR)` ending a sub or a block was worth the string where perl's is a count (no value now, D130). **D222** (the two refusals; `//` refused with `&&` and `||` though perl is silent) and **D223** (`PATH` is `/usr/bin:/bin` for perl and the program in every check, not the machine's) are the reviewer's defaults, Stevan's to overturn. Tests 4851 to 4874 refusals (`step21-refusals.py --review`), 4880 and 4881 faults, 4890 to 4892 `same`, the fixture `same-env-path`, 42 more claims. Not WRONG and written down: the two streams in one pipe are in the order the program wrote them, where perl holds stdout in its buffer (`LANGUAGE.md` says so now). Not done: the builder's `contexts.py` was not rerun after the mending, nor `step21-mutations.py` extended; `make sanitize` and the census were not rerun by the reviewer.
**Step 21b, files and handles, is built** (2026-11-28, by Fable 5.2 under Stevan's standing instruction, in the worktree `step-21`, after 21a and its second reader; `docs/PLAN.md`, step 21, has "21b, the proposal", "What the review found (21b)" and "21b, as built"; `docs/LANGUAGE.md`, "Files"; D270 to D286, the builder's recommendations and, for D284 to D286, the review's defaults; T680 to T696; the `STEP21B` rows of `briefs/claims21.py`, 81 programs, whose rows may name files). **`open(my $fh, MODE, PATH)`**, brackets and three arguments always, MODE one of the literals `'<'`, `'>'`, `'>>'`, the first argument `my $fh` or a scalar variable, the name one value by how it is written (D285, T694: to perl it is a list); worth 1 or undef, and the variable holds a handle either way, one it held opened again in place (T685, T686). **`open(...) or die LIST;`** and `|| die`, and after `close(...)`: the one statement that is two joined (D274). **A file handle is a reference** (D271): `ref` gives `GLOB`, every rule of D112, copied, stored, thrown. **`<$fh>`** is `<STDIN>` with another handle, every rule of 21a and its review (D281); `eof($fh)`; **`print $fh LIST`**, `say`, `printf`, by perl's own guess of what is a handle, narrowed, and **`print { EXPR } LIST`**, the handle worked out before the list (D278, T683, T684); `close($fh)` and `close $fh;`. **`$!`** is a string, the system's words, read only while the last `open` failed (else the fault `$! where no open has just failed`, D273), and it stands only in a string or alone on the right of `=` to a scalar variable (D284, T695: perl reads its own variable late, `say $!, f();` says what `f` left). **Three pieces of perl's state had to be faced.** (1) **errno**: an uncaught `die` exits with it when it is not 0, and an `open` that works leaves 25 (ENOTTY: perl asks whether the file is a terminal), one that fails the system's number, a read that meets the end of its input 0, `eof()` nothing; **the language keeps perl's errno** (D272, T680, T681; D151 stands for an underflow), held by `briefs/step21b-review/errno.py` over every golden test perl runs, **which every step that adds something that could move errno must rerun** (21c's file tests, 22's `log` and `sqrt`). (2) **The handle read last**: a `die` or `warn` with no newline names it and its line while it lives, which a collector cannot know, so **such a message while a file's handle that has given a line is not closed is a fault** (D279, T682); stdin's is exact as before. (3) **What is written and not yet in the file**: perl holds back 8192 bytes and closes a handle the moment it is dropped, so **no file is open twice when one of the two writes** (a fault, after a collection, D276, T692), and then the runtime buffers as it likes and a collection closes a dropped handle. Faults (D275, D277): what is not a plain file, a NUL or a character past ASCII in a name, a read, write, `eof` or `close` of a handle that is not open or is open the other way (perl is silent for a second `close`). Bytes and characters are stdin's and stdout's (D280). **Refused**: two-argument `open`, a mode with a layer or a `+` or worked out, a bareword handle, `<$h{fh}>` (a glob), `print $fh (...)`, `print $fh \...`, `print($fh ...)`, `open(...) or` anything but `die`, a `my` in `open` under a modifier or in an argument, `$!` outside a string, `${!}`, `%!`, `binmode`, `seek`, `$/`, `$.`. **In the compiler** `open` is built from nodes the tree had (the builtin named for its mode, of the path and of the target assigned `open handle`), `print` to a handle is a `call` with `to` whose first item is `print handle`, a `readline` has a `handle`; the lexer marks the handle variable and the handle's brace. **In the runtime** `runtime/file.c`: `RT_TAG_GLOB`, an `rt_file` for each handle on the context's list, closed between a collection's mark and its sweep; `io.c`'s reading takes any `FILE *`; `unwind.c` exits with perl's errno. **D282: every run of a test is in a directory of its own**, perl's and the program's, with the files its `# file: NAME=bytes` headers name (`t/run.sh`, `checks.run_dir`, the census). **Tests**: 6400 to 6412 and 6420 to 6433 from `t/models/file.py` (a file is bytes, a handle a record), the faults 6440 to 6500 from the model, 6520 to 6608 refusals from a table (`briefs/step21b-refusals.py`), `runtime/tests/file.c`, four fixtures of the oracle; 2656 is a fault test now, and the messages of 1937, 3145, 4818, 4819 and 4827 to 4830 changed; **2,490 golden tests, 161 unit tests, 1,567 statements about perl**. **The review** was the builder's own again (no second agent could be started): `hunt.py`, 3,453 programs in seven families beside perl in directories of their own, found nothing of 21b's; **reading perl's account of `open` and `$!` against the build found two WRONGs, T694 and T695**, mended (D284, D285), **and reading perl's lexer a third, T696, in steps 10a and 15**: `warn $x -1;`, `die $x -1;`, `join $x -1, ...` and `reverse($x -1, 2)` do not compile under perl, which guesses a file handle after every list operator, and the compiler had run them; refused now by T111's rule (D286). **Broken on purpose** (`briefs/step21b-mutations.py`): 104 of 115 caught the first time. Eight holes, closed: a handle a sub dropped, with no collection at every allocation (6409, and the runtime's own test run without the knobs too); a handle opened again while it is open for writing (6403); the system's limit on open files, which no test met on a machine that allows 20,000 (a run has 256 now, D282); `printf` to a handle not looked at for a character past ASCII (6500); the end of a file looked for again (6433); `print $x if`, `print $x x 2` and `print $x != 2` taken for a handle (6411). Two lines nothing read, taken out. One breakage nothing can see: `open` worth `true` where perl's is `1`. Run again whole, after the holes were closed and T696 mended: 113 of 114, the 114th that one. **The census** (`make census`, sorted): the census's probes have no files to read, and 20 of those that stopped at `open` or `<$fh>` open one in memory, `open($fh, '<', \$text)`, which is not in the language: 5 are LOUD (D112's fault, the name being a reference), 15 are refused by design (D110) and moved, with 3 more (2 D270, 1 D55); 2 wait for step 19 and 1 for 21c; none is SAME that was not. **1,349 SAME, 187 LOUD, 1,172 REFUSED (426 for a later step, 746 open), 4 UNJUDGED, of 2,712 run, 2,868 by design, no WRONG**, no probe left SAME. Green on the final tree: `make check`, `make test`, `make census`, `claims.py`; **not finished**: `make golden-clang` (2,333 of 2,490 passed, none failed, when the session ended) and `make sanitize` (run only over 21b's model tests, before the review's amendments). Doubtful or left: **no second reader, and 21a's found six where its builder found one**; errno is a claim about the whole language, held by 295 programs; D279 will be met by ordinary programs (a `die "bad line"` in a loop that reads a file); a handle dropped in a block and its file opened again in the same function can fault where perl is fine; nothing run on a Mac (`isatty` is asked, not assumed); **21c is not built** (file tests, `unlink`, `rename`, directories), and must see D272 and D276. **A reader who did not build 21b has reviewed it since** (2026-11-28, Fable 5.2 in a session of its own; `briefs/step21b-review/INDEPENDENT.md`, its driver and ten files of cases in `reader/`, which compare the files a run leaves too): 10,292 programs beside perl, and **three ways to be WRONG, T697 to T699, one cause, mended (D287, the reviewer's default)**: perl takes a handle before the rest of its statement is worked out and counts no reference for it, so `print $w drop(), "t";` where `drop` assigns `$w` writes nothing under perl (`print() on unopened filehandle`) and wrote `st` here (refused: no item of the list of a `print`, `say` or `printf` to a handle may change what gives the handle); `open($fh, '<', f())` where `f` assigns `$fh` dies under perl and opened another variable's handle here (refused: the name may not change the variable); and the name sees a handle in the variable, `open($fh, '<', defined($fh) ? 'a' : 'b')` opens `a` (agreed: **`open` makes or takes its handle first, then works its name out**, and the runtime's three functions take the handle first). Tests 6609 to 6618 (refused), 6630 and 6632 (`same`), 6631 (a fault); 12 claims; five breakages more and one of the builder's rewritten, the 119 run again whole, 118 caught and the builder's one that nothing can see; **2,503 golden tests, 161 unit tests, 1,579 statements about perl**; green under gcc, clang, and UBSan with ASan on the final tree. What stood: errno over 2,740 sequences, `$!`, D276, D279, the guess of a handle. **Mended since (T700)**: `for (...) { open(my $fh, '>>', 'log.txt') or die ...; print $fh ...; }` with no `close` was D276's fault the second time round, the `print` having left the handle in a temporary slot (and a block's `my` in its own) that the collection still saw; now a frame in a call of a sub or in an `open` says which slots it uses (the variables in scope, by the resolver's count, and the temporaries made), a collection empties the rest (`rt_frame`'s `live`, `base` and `top`), and a `map`'s, `grep`'s or `sort`'s list and variables are let go as it ends, so it runs as perl does, three stores a call (about 3 per cent on a loop that calls a sub each time) and no rule changed. Tests 6633 to 6645 (`same`), 6646 to 6650 (the D276 faults that stay), a case of `runtime/tests/collect.c`, fifteen breakages more in `step21b-mutations.py`, all caught. **Merged into main (2026-11-28)**, after 17a, 16d and step 22 (`docs/PLAN.md`, "21 merged with 17a, 16d and 22"; `docs/briefs/merge-21/`, 124 programs beside perl, 87 the same, 23 a fault, 14 refused, no WRONG): T700's watermark is set before a method call and a `new` too (a class's `$self` is its first depth slot, its fields no slots of a frame; 6900, 6901, each red with the arming taken out); **D290**, `open(...) or die` is D260's rule, so `or return`, `or next`, `or last` after `open` are in and a modifier after `or die` is refused (6538 a `same` test, 6902); `do { } while ($l = <$fh>)` is tested with `defined`, as perl does; **T720, a WRONG of the merge alone, found by the golden suite and mended**: D245's code for a call for nothing built what a sub gives back as a list, so `sub f() { return <STDIN> } f();` read every line where perl reads one (6904); `(<STDIN>) x N` given back to a call for nothing is D245's fault (6903); `RT_TAG_GLOB` is 16; `rand <` is D207's refusal again and a heredoc right after `print $fh` is written to the handle (2656 is 21b's fault test); errno (`step21b-review/errno.py`, which now stops before `__END__`) over every golden test perl runs, step 22's included, nothing unexplained, and step 22's functions beside an open and an underflow, constant and at run time, each the same or a fault; **2,989 golden tests and 54 examples, 167 unit tests, 1,874 statements about perl** (20 of them `roles` rows, not run here); the census, sorted: **1,507 SAME, 184 LOUD, 413 REFUSED (378 later, 35 open), 4 UNJUDGED, of 2,108 run, 3,776 by design, no WRONG**, no probe left SAME; green under gcc, clang, and UBSan with ASan (both passes).
**Step 19, regex matching, is built** (2026-11-27, by Fable 5.2 in a worktree of its own, branch `step-19`, beside 17a on `main`, under Stevan's standing instruction; `docs/PLAN.md`, "19, 20. Regexes", has the proposal, "What the review found" and "19, as built"; `docs/LANGUAGE.md`, "Patterns"; D225 to D238; T540 to T559, 41 rows of `briefs/claims19.py`). **`EXPR =~ /PATTERN/FLAGS` and `!~`**, written `/.../` or `m` with a bracket hard against it (D227); **where one value is wanted a boolean, where a list is the captures** (undef for a group that took no part, `(1)` with no group, nothing when it fails), **and `/g` where a list is wanted** every match (D235; a match of two groups or more, or `/g`, is list-shaped, D18). **The subset** (D226): characters and their escapes, `.`, classes, **`\d \w \s` exactly perl's, Unicode's for every string** (tables written into `runtime/regex.c` by `briefs/step19-tables.py`, which asks perl of every character), `^ $ \A \z \Z \b \B`, `* + ? {n,m}` greedy and lazy, groups, `(?:...)`, `|`, `\1` to `\9`, flags `i m s x g`. **The compiler compiles a pattern** (`compiler/src/regex.ts`) **into a program for a backtracking machine** (`runtime/regex.c`), perl's order of trying, the program a constant of the generated C. **No `$1`** (D228: captures only by the list), **no variable in a pattern** (D229), **`/i` is ASCII's**, a fault on a string past ASCII (D230), **no quantifier on what can be empty and no capture inside a repeated group** but the repeated group itself (D231, T540: perl forgets such a value by rules of its own), **a match past the limit on steps is the fault `pattern match too long`** (D232, which D244 amends: see the end of this paragraph), no `/g` where one value is wanted (`pos` is cut, D233), no pattern alone (D234). **The review** was the builder's own pass (no agent could be spawned): `briefs/step19-review/patterns.py`, random patterns held to perl, found two shapes perl warns of or dies at (T556, T557), refused now; 10,000 patterns after, 4,824 taken, none differs. Tests: 5100 to 5103 from `t/models/rematch.py` (a matcher of its own), 5200 to 5202 by hand, faults 5300 to 5308, refusals 5400 to 5468 (`briefs/step19-refusals.py`), `runtime/tests/regex.c` (the limit at its edge). Broken on purpose (`briefs/step19-mutations.py`): 65 of 71 caught the first time, six holes closed by 5202; all 71 caught when every breakage was run again. The census (`make census`, sorted): of the 226 probes that waited for step 19, 11 SAME, 1 LOUD, 72 refused by design and moved (36 D228, `$1`; 17 D92, `$1` in a string; 7 D233, `pos`), 133 wait for step 20 (`s///`, `split`, `tr`), the rest for other steps or open; **1,312 SAME, 179 LOUD, 1,160 REFUSED (353 for a later step, 807 open), 4 UNJUDGED, of 2,655 run, 2,925 by design, no WRONG**, no probe left SAME (one did, `m =>`, a word before a fat comma, and the lexer was mended before the step ended). Left: step 20 (`s///`, `split`, `tr`, `qr`, named captures); `$1` waits for a proposal. **An independent review followed** (2026-11-28, a second agent that did not write the step; `briefs/step19-review/README.md`; D239, the reviewer's defaults, Stevan's to overturn; T560 to T570). **It found four programs that printed what perl does not**, all refused now: `"1" =~ /a/ ** 2` (`**` binds tighter than `=~`, so perl matches `$_`, T561); `/[\N{U+41} ]/x` (perl skips the blank after `\N{U+...}`, in a class too, T567); **and two bugs of perl 5.42's own**: after a lazy quantifier before a character past U+00FF its answer goes by whether it keeps the subject as bytes or as UTF-8 (T569: a past, which a string here has not), and for a count of a string inside a group repeated at least twice, `/b+&(?:a{2}){2}/`, its optimiser says no to strings the pattern matches (T570; `(?:aa){2}` and `(?:\d{2}:){2}` are in). Six shapes perl warns of or dies at were taken, and are refused (T560, T562 to T566): a `!~` match on the left of a match, `\x` and one hex digit, `$#` under `/x`, a count with a leading zero, a class that looks like a POSIX class without its brackets (`:`, `=` or `.` twice, or one of them and three letters in a row: `[\w.]` is in, `[aeiou.]` is `[aeiou\.]`), a negated class that leaves no character. Its tools are kept: `differential.py` (a wide grammar; every pattern to the compiler's whole front end and to perl, the ones both take run compiled and under perl: **on the final tree 321,432 pairs of a pattern and a subject, none differs**, 40 of them in five patterns that fault at the step limit), `pasts.py` (perl alone, each subject as bytes and upgraded: 108,918 pairs, one answer each), `counts.py` (perl against Python's `re` over T570's family: 714 of 20,000 patterns wrong in perl, all refused), `folds.py`, `posix-classes.pl`. Tests: 5469 to 5497 refusals (`briefs/step19-review/review-refusals.py`), 5500 to 5503 `same`. **What stood**: the match as an expression (where a list and where one value is wanted, the precedences, the slash that divides), about 190 programs by hand. **The review left one note for Stevan, T568**: the step limit was met by plain patterns, since a failing match that begins with a repeat was quadratic (`/x+y/` faulted on 2,260 `x`), and it did not grow with the string (`/(\w+)/g` faulted on 4.5 MB of words). **That is answered** (2026-11-28, a third session; `docs/PLAN.md`, "The step limit, a proposal" and "as built"; D240 to D244, the builder's recommendations, Stevan's to overturn; T571 to T574). **The matcher remembers where it has been** (D240): the compiler puts a `MARK` wherever more than one way leads in a pattern's program (after a row of alternatives, at the top of a loop, after a count's optional part), the runtime keeps a bit for each mark at each byte of the subject and fails on coming to one a second time, so with no backreference every instruction runs at most once at each byte and **a match takes time in proportion to the pattern times the string**; it is the same machine in the same order, so the match and its captures are the same. **Nothing is remembered for a pattern with a backreference** (T572), and between the matches of a `/g` the byte the last match ended at is forgotten (T573). A greedy `X*` of one character is a `RUN`, one frame of the stack however long (D241); a program that begins with `^` or a character is tried only where it could match (D242); **the matcher's memory is counted against the cap** (D243: the stack `out of memory`; no room to remember, or more than 64 MB of it, and the machine goes without); **the limit is 10,000,000 steps and 4 for each word of the program at each byte** (D244), which only a pattern with a backreference comes to (`/(y?)x+\1z/` on 12,000 `x`; `/(\w+) \1/` on a megabyte of one word). **`CURLY_RE_PLAIN=1`**, a fourth environment variable a compiled program reads, is the matcher without all that, for the tests. `/x+y/`, `/\s+$/`, `/.*b/`, `/^a*$/`, `/needle/`, `/(\w+)/g` and `/(a+)+b/` on ten megabytes answer as perl does in 0.03 to 1 second (`briefs/step19-limit/measure.py`; they all faulted before); a loop of a group, `/(?:a|b)*c/`, is still 24 bytes of stack a character. **Checked by a fourth session, asked to doubt it** (`docs/PLAN.md`, "The step limit, as built"): the argument read again against the code, nothing found wrong and nothing changed. **Held to perl** with `differential.py`'s subjects lengthened to 300 to 5,000 characters for three patterns in ten: 382,146 pairs, 24,794 of them long, none differs, sixteen patterns fault and each has a backreference. **Held to itself**: `briefs/step19-limit/onoff.py`, every program run with and without `CURLY_RE_PLAIN`, in the review's four modes and a `dense` one of its own (patterns over `a` and `b` nested deep, which went red against two broken copies): 2,676,730 lines the same and none different. Tests: 5104 from the model (long runs), 5504 to 5508 `same` (megabytes; 5507 the lines a mistake in D240 to D242 gets wrong), 5302 and 5303 now fault by a backreference, faults 5509 to 5511, refusals 5512 to 5515 (T571: `a+ ?` under `/x` is `a+?` to perl, and `m /a/` it takes; the messages had said otherwise), `runtime/tests/regex.c`. Broken on purpose, the 36 named `limit:`: 34 caught the first time, two holes closed, 36 the second time. **No test asks perl for a long match it is slow at** (T574: perl was stopped after 110 seconds on `/((?: hay)+)$/` over 2.8 MB, which the matcher answers in a tenth of a second). **What every later step with patterns must ask**: T569 and T570 are perl's bugs, met once in half a million random matches each; there may be a third. **And of every construct step 20 adds to a pattern: does anything after a mark read what differs by the way the machine came there?** A backreference does, and is not remembered through. **Merged into main (2026-11-28)**, after 17a, 16d, 21 and 22 (`docs/PLAN.md`, "19 merged with 17a, 16d, 21 and 22"; `docs/briefs/merge-19/`, 95 programs beside perl, 64 the same, 17 a fault, 14 refused, no WRONG once mended): the lexer reads `m`, `s`, `y` and `tr` after an arrow, after `method` and as an attribute's argument as names; a slash after `rand` or `srand` is D207's refusal, and after `:param`, `:reader` or `:writer` the `//=` of a field's default (4000); `$0` is no match variable; a match of an object or a handle is D112's fault; `(*VERB)` is refused by name (6906), where the message had said perl does not compile it; **T721, a WRONG of the merge alone, found by the interaction programs and mended** (**D291**): a match under `/g` given back to a call for nothing, which perl matches once, moving `pos`; D245's fault holds for it (6905); the census's reason table takes `code in a pattern` as D20's; **3,122 golden tests and 54 examples, 168 unit tests, 1,960 statements about perl** (20 of them `roles` rows, not run here); the census, sorted: **1,525 SAME, 185 LOUD, 277 REFUSED (235 later, 42 open), 4 UNJUDGED, of 1,991 run, 3,893 by design, no WRONG**, no probe left SAME; green under gcc, clang, and UBSan with ASan (both passes).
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
**Step 17a, classes, is built** (2026-11-27, by Fable 5.2, on D170 to D178 and D187; `docs/PLAN.md`, "17a, as built", has the account and the builder's defaults; `docs/LANGUAGE.md`, "Classes"; T440, T441). **`class NAME { ... }` and `class NAME :isa(PARENT) { ... }`** at the top level, under **`use experimental 'class';`** (D16's list now, one spelling), a block of declarations alone (D171): **`field $x`, `@a`, `%h`**, a default with `=`, and `//=` or `||=` for a `:param`; **`:param`, `:reader`, `:writer`**, each with a name in brackets or not, hard against its colon, once; **`method`**, with a signature or none, `$self` the object, read-only; **`my method`**, called `$self->&NAME(...)` below it; **`ADJUST`**. **`NAME->new(PAIRS)`** and `__CLASS__->new`, the pairs looked at before anything is made, an odd count, an unknown name, **a name twice (D187)** and a missing required one each a fault; **construction perl's two passes** (T400), each argument copied at its field's turn (T427). **`EXPR->NAME(ARGS)`**, the invocant worked out first and read at the call (T405, T429), dispatched by the object's class's table, the parent's where it has none; `$self->SUPER::NAME` the written class's parent (T431); `isa`, `ref`, `blessed`, `reftype`; an object a reference by D112 everywhere. **Every walk takes a method call as a call of every method of its name** (D172), `new` as a call of every default and `ADJUST` of its chain (and of every class below for `__CLASS__->new`), a reader as a read and a writer as a store (D178); **a field is a container** (D175): frozen by a loop, reached by `\`, captured by a closure, a scalar one a cell for the object's life (T432). Every refusal of D171 to D178 (`main::helper(...)` for a sub from a class, T422; the names a method or a class may not have, T423, T425, T426; `$self` and fields not declared again, T430). **In the compiler** `class`, `field`, a `method` on `Sub` (the readers and writers made by the parser as methods of one statement, `init` the fields' defaults), `methcall`, `new`, `curclass`, `isa`; the resolver numbers every class's functions after the named subs, a field a declaration of no function's (`owner` -1, its slot its place in an instance), and gives `targetsOf`, `newOf`, `isaOf`, `selfOf`, `fnClass`, `fieldOf`; every function of a class is an `rt_code_fn` handed the invocant's place as `self`; `genInit` and `genNew` write the fields and the constructor. **In the runtime** (`runtime/obj.c`) `RT_TAG_OBJ`, an instance a block of the collector's (its class, then its fields); a class an instance of `Class`; **the core, `Object`, `Role` and `Class`, bootstrapped (D182)** in the context, made by a program that declares a class; dispatch by number, and **the runtime still calls no generated code** (D83). **Tests**: 4000 to 4003 and the faults 4020 to 4068 from `t/models/obj.py`, 4004 by hand with perl's answers, 4005 a `new` test (a hash field's reader, D27), 4006 objects in cycles under a cap of 8 MB, 4007 construction nested 500 deep, 4100 to 4221 refusals from a table (`briefs/step17a-refusals.py`), 4008, 4009 and 4070 by hand from the breakages, `runtime/tests/obj.c`; the four refusals of earlier steps that named step 17 have their new messages (1925, 1927, 2118, 3505); the oracle's reading rule learned hash fields and methods (75 fixtures). **2,354 golden tests, 165 unit tests, 1,385 statements about perl** (`claims.py` now counts a row it could not run, a `roles` row with no roles perl, apart from one that differs). **Broken on purpose** (`briefs/step17a-mutations.py`, the runtime and every pass of the compiler): 88 of 98 caught the first time, nine holes closed (4008, 4009, 4070, the refusals 4214 to 4218), one breakage nothing can see (an `ADJUST` block's label), changed for one that shows; run again whole with three more breakages, 101 of 101. **T441, found finishing the step after the build's commit**: `$o isa A - 1` printed `0`, and `$o isa A < 2` and `2 < $o isa A` ran, where perl compiles none (T52, this step's own trap, which only `SURFACE.md` had): an operator that binds tighter than `isa`, or a comparison of the row below, is refused after `isa NAME`, and an unbracketed `isa` on the right of such a comparison (4219 to 4221). **The census** (`make census`, sorted): of the 124 probes that waited for step 17, 7 SAME, 73 refused by design for D19 and 24 for D16 (they spell the pragma `use feature 'class'`; rewritten by hand, 15 of them print what perl prints, and none differs), 15 open; **1,307 SAME, 178 LOUD, 1,141 REFUSED (280 for a later step, 861 open), 4 UNJUDGED, of 2,630 run, 2,950 by design, no WRONG**, no probe left SAME. Green under gcc, clang, and UBSan with ASan. Doubtful or left: the defaults in "17a, as built" are Stevan's to overturn; D172 and one name a field for every instance are blunt; `use feature 'class'` as a second spelling is his to take or leave; not yet run on Stevan's Mac. **An independent review followed** (2026-11-28, a reader who did not build the step; `briefs/step17a-review/README.md`, its driver and cases in `reader/`; D300 to D304, the reviewer's defaults, Stevan's to overturn; T730 to T736): 18,548 programs beside perl, and **seven findings, each mended**. Four are 17a's: `->&m` in `my method m` itself, which perl does not see there and dies at (refused); `method hook { }`, empty with no signature, which gives perl the object and its arguments where a list is wanted (a fault there); a method named `_` or `SIG`, which perl keeps in `main` (refused); `sub A::f`, which made C that did not compile (refused). **Three are older and not classes' at all: T733, a WRONG since step 13a**, the items of `[ ]` and `{ }` never looked at by D76's walk (`[$x, ($x = 'y')]` held `x`); **T735, a WRONG since step 8**, `substr` among a call's arguments, in the list of a `for`, `map` or `grep` and in `sprintf`'s, a place to perl and read late (it names its string for D76 now); T736, a brace first in a hash's key or in the brackets after `sort` or `say`, which perl guesses to be a block and does not compile. What stood: construction, `isa`, D172 through every way of changing but `[ ]` and `{ }`, the invocant, D112, the collector. Tests 7000 to 7031, 36 claims, 19 breakages each caught; **3,154 golden tests and 54 examples, 168 unit tests, 1,996 statements about perl**; the census unchanged (1,525 SAME, 185 LOUD, 277 REFUSED, 4 UNJUDGED, of 1,991 run, no WRONG); green under gcc, clang, and UBSan with ASan (both passes); the usability list is in the README, nothing of it mended. **17a is built; next is 17b (roles), to be proposed in full and not started without Stevan.**
**Step 24, grey-static's three ports** (2026-11-29, Stevan's asking:
port what can be, and decide later whether these classes become a
library or a census test; the answer given was neither yet, examples
now and the library at step 18). `examples/grey-functional.pl` (7
classes, 13 test files), `grey-stream.pl` (27 of `stream/`'s 30 and the
functional classes they use, 15 test files) and `grey-util.pl`
(`Option`, `Result`, 2 test files): each `same`, its `.expected` perl's,
and each line what the tests' own `@expected` say. `examples/BENDS.md`,
"grey-static: three ports", has the bends and 17 new rows of
`claims24.py` (`E24-gs-...`), all as said. The cost is D171 (9 class
methods, and 12 of the 48 files of the three directories have one),
then D18 (a ternary of a list and a string, faulted where one value is
wanted); nothing was caught; the port found that grey-static's
`None()->or_else(...)` is always `None()`. `PLAN.md`'s survey of
grey-static, made by pattern before step 17, keeps its numbers under a
paragraph of what compiling showed.

**D323, class methods, and grey-static's numeric classes**
(2026-11-29, Stevan: "Add class methods, then finish the port"). A
`sub` in a class is a class method: called on a class's name (found as
the program compiles, along `:isa`), on `__CLASS__` in a method, or on
the class method's own first parameter, which is read-only and may
call `new` (both found as the program runs, by the class's name, among
the classes at or below the one written in). A name is a method or a
class method in the whole program. An independent review before the
build found six programs the first text would have let differ (T785 to
T790: four names a class method could take, and the classes the walks
see); the decision was amended and the build refuses or agrees with
perl on each. Tests: golden 8500 to 8509, 4120 turned from a refusal
into a `same` test, four refusals' messages, unit tests of the parser
and resolver, 16 claims (`D323-...`, all as said). The three grey-static
programs were written again with class methods; then
`examples/grey-tensor.pl`, `grey-vector.pl` and `grey-matrix.pl`, the
numeric classes and their tests (812, 497 and 1,033 checks), each
printing what perl prints.

**D324, `refaddr`, and grey-static's concurrency** (2026-11-30,
Stevan: commit the concurrency that runs, and fix the `refaddr` gap; the
actors when concurrency is done). `refaddr` had been In on the surface
since step 17 and was never built: now the address of what a reference
is to, which agrees with `==`, undef for what is no reference (golden
test 8600, three claims). `examples/grey-executor.pl`, `grey-flow.pl` and
`grey-flow-more.pl`: grey-static's `concurrency/util/` and
`concurrency/reactive/` with 25 test files, 170, 121 and 158 checks, each
printing what perl prints, on a simulated clock for ScheduledExecutor.
The actors wait for step 29.

**The benchmarks are built** (2026-11-30, D325; `bench/README.md`): `make bench`, sixteen programs (eleven micro, five macro), each run under perl 5.42 and compiled at three sizes, every run held to perl's output before it is timed. The first run on the cloud machine (4 cores, gcc 13.3): fifteen of sixteen agree and are timed, with curly/perl at the largest size from 0.36x (closures) to 2.84x (io), and a geometric mean of 1.06x over the micro ones, 1.24x over the macro and 1.11x over all; every growth within 0.15 of perl's but one. **`append` passes its 30-second timeout at its first size, where perl takes 0.05 seconds: `.=` copies the whole string every time (T791)**, the first thing the benchmarks found. **Fixed by D326** the same day: a long result of `.=` in a buffer with room, the next `.=` written there; `append` at a million appends in 0.23 seconds against perl's 0.06, its growth 1.06 against 0.94. Test 8301 runs out of memory under the test knobs without it; three breakages (the numeric read's copy, the buffer's mark, the check that a string ends where its buffer does) each caught. Both of the harness's checks were broken on purpose and went red: `push` made linear in the array's length gave `GROWS FASTER than perl` (size^2.10 against 1.22), and a perl that printed one line more gave `DIFFERS` and exit 1. **A report on what perl's core could lend the runtime** followed (`docs/briefs/perl-core/`, by a reader who did not build the runtime, with perl 5.42's source): fourteen techniques ranked, eleven prototyped in a copy of the runtime, all of them ideas to reimplement and none code to port; and **T792, `shift` moving every value behind the first**, so that a queue drained with it took time in its square. **Fixed by D327**: `shift` moves the start and `unshift` uses the room, as perl's `av_shift` and `av_unshift`; a million shifts in 0.05 seconds under the test knobs, where they took minutes; test 8302 and `bench/queue.pl`, both red on the old runtime, and three breakages caught (an `unshift` without perl's slide, a `shift` that moves the values, a `free` of the moved start). The rest of the report is not taken up, and waits on Stevan.

**Benchmarks of grey-static's ports** (2026-11-30, Stevan: realistic scenarios rather than one class at a time; Flow's scaling through its executor chain; two networks from stevan/p5-matrix-utils; the classes generated. D325, amended for a third kind, `port`). Six programs, each made by `tools/grey-bench.py` from `bench/grey/NAME.pl` and an example's classes, and checked current by `t/checks.py grey-bench` (made to fail three ways: a made file edited, an example's class changed, a made file with no scenario). `grey-stream` and `grey-flow` do the same work (a made-up log parsed, filtered, keyed and totalled) and print the same; `grey-flow-depth` and `grey-flow-fanin` take the operations chained, or the publishers merged, as the size; `grey-xor` is p5-matrix-utils' `xor_training.pl` and `grey-mlp` its `mnist_training.pl` network on made-up 8x8 digits, each class as written but for marked bends, and each learning (XOR solved; the digits at 100% by the third epoch). Every run agreed with perl. The first run on the cloud machine (4 cores, gcc 13.3), curly/perl at the largest size: `grey-flow` 0.47x, `grey-flow-depth` 0.43x, `grey-stream` 0.71x, `grey-xor` 0.45x, `grey-flow-fanin` 0.98x, `grey-mlp` 1.30x; 0.66x over the six. For the same 40,000 lines, pushing through Flow takes about eight times as long as pulling through Stream under perl (1.62 and 0.21 seconds), and five times here (0.77 and 0.15). **`grey-flow-fanin` grows faster than perl** (size^1.53 against 0.92 at 32 to 128 publishers, and 1.42 against 1.02 in a second run). Its instructions grow exactly with its width; its time per instruction does not. **Found** (Stevan asked, 2026-11-30; `docs/briefs/fanin/`): each collection walks the list of every block, which `malloc` scatters, and once the heap outgrows the 2 MiB L2 nearly every block visited is a miss (cachegrind with a 2 MiB last level: 37,772 misses at width 64, 36 million at 256); glibc's `malloc` and `free` add their own. perl counts references and never walks its heap. The same binary with jemalloc preloaded is linear and twice as fast; collecting less often is not the remedy. A prototype (`docs/briefs/fanin/carve_patch.py`: the perl-core report's T8, with small blocks carved from chunks of their own size) halves fan-in and takes the suite's geometric mean from 1.08x to 0.90x, but fan-in still grows faster than perl; the brief gives the options. **Deferred by D328** (Stevan: until classes, modules and types are in, which could all move it; the brief kept as data, and `PLAN.md` steps 25 and 26 say to revisit it). `grey-mlp` was first thought to grow faster too (100 to 800 samples, 10.7x against perl's 5.9x), but that rested on a slow first run of perl's; a second full run gave both size^1.00, and 400 to 1,600 samples took perl 5.3x and curly 5.7x. `grey-mlp` slower than perl at all is the per-operation cost of floats: `numeric`, `integral`, `whole_of` and `compare_numbers`, the tags checked and perl's integer-or-double rule (D35), are about 38% of its instructions.

**ScheduledExecutor's timers** (2026-11-30, Stevan: refactor `_get_next_timer` if it is a problem; `examples/BENDS.md`, "Changed, not bent"). A probe of many timers found first that the run loop could turn for ever, under perl as here: `should_wait` made a wait under a millisecond 0, `1.025 - 1.024` is `0.000999...`, and the simulated clock, which moves only by waiting, stopped just short of the next timer (two timers a millisecond apart are enough; the tests had never met it). Then three scans of every timer, each called once a timer: `_get_next_timer`'s grep, `cancel_scheduled`'s search and `schedule_delayed`'s sort. Four changes, each marked `change:` in the three examples, which print what they printed: a wait of more than 0 is waited, and a count, a hash and a halving in place of the scans. Under perl, 4,000 promises a millisecond apart, half under a cancelled timeout: 4.7 seconds with the hang fixed, 2.2 with `_get_next_timer` too, 1.8 with the hash, 0.13 with all four; here 0.15, 0.67 and 2.9 seconds at 4,000, 16,000 and 64,000 against perl's 0.16, 1.1 and 16.9 (perl's own growth there is the `splice`'s move of the timers after the new one). A test of the port's own at the end of `grey-executor.pl` (178 checks now) hangs on the old class, under perl and compiled.

**The ML probe** (2026-11-30, Stevan: machine learning in the language without reinventing its wheels; `docs/briefs/ml-probe/`). Can perl stay the oracle for a program that calls an ML engine? perl 5.42 through FFI::Platypus 2.12 and plain C (standing for the language, which has no foreign calls yet) made the same calls of ggml 1.1.1 (CPU): a matrix multiply, and XOR trained with ggml's own gradients and SGD step. **Byte-identical**, every float, at 1 to 4 threads; a one-ulp change on one side shows; ggml's product differs from perl's own arithmetic in 668 of 1,024 elements, so the match is the shared engine's. Deterministic for a given thread count, not across 1 and several. A foreign call from perl costs about 80 to 150 ns. ggml's errors call `abort()` (status 134, past `eval`), so a binding must check shapes itself. **Decided, D329** (Stevan): FFI::Platypus as a dependency of the tests is fine, GPU runs are left unchecked, and it is taken up as step 18b, foreign functions, once modules (step 18) are built, for any C library and not only ML. The probe's `run.sh` was made to fail (a learning rate changed on perl's side: exit 1), and written for macOS too, not run there.

**Step 17b, roles, is built** (2026-12-01, D332 to D337; `PLAN-ARCHIVE.md`, step 17, "17b, as built"). Proposed after probing the roles perl, which `tools/perl-roles/build.sh` now builds in the environment's setup script (D334); every recommendation taken (D332 to D334). The proposal's review found six ways to be WRONG (T813 to T826): the first, that the roles perl composed a role reached by two paths once a path, reopened D332, and Stevan chose to mend the branch (D336), done in `tools/perl-roles/` (perl's whole suite, 2,931 files and 1,339,645 tests, Curly's 3,270 golden tests as the oracle, and a new `t/role/role_diamond.t`); D335 answered the rest, with Stevan's simpler rule for fields. The build: `compose.ts`, a pass that copies each role into the classes that do it and reads each role where it stands; origins in the resolver; `rt_does`; the second oracle in `t/checks.py`. Tests 4300 to 4396 (5 `same`, one of them a model's, 9 faults, 77 refusals), 130 claims about the roles perl. The review of the build found two more ways to be WRONG (T827, T828), refused by D337, which Stevan confirmed, with the refusal for T827 rather than a second mending, and a role's code reaching no class method as the design. Roles went into the fuzzer's typed generator the same day (400 programs, 121 with roles, none WRONG; two breakages, each seen within seven programs).

Not agreed: what the decisions leave to steps, listed at the end of
[`docs/DESIGN.md`](docs/DESIGN.md).

## Step 17c: representations (2026-12-01)

Proposed from Stevan's sketch and taken whole (D338 to D340); the
referee, a translation of each class with `:repr` into the blessed
packages it means, built first (`tools/repr-referee/`, 19 tests of its
own); the proposal and the referee reviewed by a reader who wrote
neither (`docs/briefs/step17c-review/`, 11 findings: the referee gave an
empty method the value 1, T836; the proposal's `CODE` wrapper would have
made `__SUB__` the object, T837; perl's `isa` of a reftype's name, which
17a got WRONG for a class named `OBJECT`, T838), answered by D341 and
confirmed by Stevan, its refusal of a class named as a reftype built
first. Then the build: `rt_array`'s `blessed`, `rt_repr_new`, the class
lookups of `obj.c` for both kinds of object, `rt_code`'s unwrapping of a
`CODE` instance; `:repr` parsed, D339 refused, `genNew` for such a
class; the referee in `t/checks.py`'s oracle and `make checks`. Found in
building: `compose.ts` dropped `:repr` in a program with a role (T4791).
Tests: 7 `same`, 8 `fault`, 16 `refused`; every class test under ASan
and UBSan, 306, none failed. Every block is 8 bytes larger.

## Step 17c: the independent review of the build (2026-12-01)

A reader who wrote neither the build nor the referee
(`docs/briefs/step17c-build-review/`, 9 findings, 26 programs of attacks
that held) found no WRONG and no crash, sanitizer or collector finding.
D342 mends what it found: the referee's reading of a `/` after a
subscript, its modules and its `isa`; `check.sh`'s test with no words;
three untrue messages (T840, T841); the oracle's pattern; a fault message
that cut a character. `\@$self` stays refused (Stevan, D342(e)).

## Step 18a: modules, the program's own files (2026-12-02)

Proposed, reviewed and built in one day. The outline's five questions
were put to Stevan with a recommendation each and taken as recommended
(D344): `curlyc -I`, `use` at the top, cycles refused and a file naming
only what it uses itself, no imports, no core modules; the step cut into
18a and 18d. Fourteen traps from running perl on programs of several
files (T847 to T860). The adversarial review of the proposal
(`docs/briefs/step18a-review/`, a reader given the proposal and perl)
found eight programs the rules accepted and a closed world would have
run to another answer, and seven smaller things (T861 to T875): a sub
that takes a class's name, `use open` across files (D345), a role's
method in another file, `main::f` under a package line, `Name.pmc`,
perl's version and machine directories under `-I`, a file of perl's own
preamble under `-I`, and how perl spells a path. The order of running
and the rule for what a file may name held. Then the build
(`PLAN-ARCHIVE.md`, "18a, as built"): `compiler/src/load.ts`, a file's
number on every position, a sub's whole name from the parser on, a scope
for each file in the resolver, the file's number above a line's 32 bits
in the generated C, and perl's tail on a `die` out of a module. 105 golden tests (33 run, 72 refused), 46 claims, 70 breakages all caught,
6 unit tests of the loader; every program of the review the same as
perl, refused or a fault. The census did not move. D346 records what the
build chose where the proposal left room.

## Step 18a: the independent review of the build (2026-12-02)

A reader who wrote none of it (`docs/briefs/step18a-build-review/`, about
330 programs held to perl) found three programs that ran to another
answer: a package's sub named as a class or a role (T876), files perl's
preamble looks for and `%INC` never showed, with the `.pmc` of any
(T877), and a thousand `use` lines deep (T878). Each is refused now and
a test (D346(h)). No crash, no warning on the generated C, no sanitizer
finding. It also found this log's counts of tests wrong, mended above.

## Step 18a: the fuzzer of modules (2026-12-02)

Stevan asked whether modules had a fuzzer; they had not. `modgen.py` and
`modrun.py` (`docs/briefs/fuzz/README.md`, "Modules") write a main file
and a graph of modules, mutate two in three into what 18a's rules are
about, and hold each to perl. In its first two hundred programs it found
two WRONGs that two reviews and 105 tests had not: `__PACKAGE__` in a
module with no package line (T879), and a role of another file whose
fields move in the class, where the roles perl loses the role's file's
variables (T880; D348). Both refused, with tests and breakages, and
both refusals confirmed by Stevan: the first is probably a mistake in
the program, the second a bad use of roles. Then 20,000 programs: 12,767 the same as perl,
7,213 refused, 19 faults, 1 unjudged, none WRONG.

## Step 18d: imports (2026-12-02)

Stevan set the shape (D350): imports are of subs alone and lexical, a
sub is marked `:export` where it is declared, classes are seen as they
were, and perl referees with a variation of grey-static's `importer.pm`;
then "as recommended" to three questions (`use Test qw(ok is);` for the
spelling, nothing imported without a list, no `:export` in a class).
Seven traps from running perl with the referee (T881 to T887), the
worst that a `sub` or a `method` with an import's name becomes a new
body of the import. An adversarial review (`docs/briefs/step18d-review/`)
found two programs that differed: a sub called `_` in a package, WRONG
since 18a and refused now (T888), and the referee's own `require B`
finding a module of the program's (T889). Built in the parser and the
resolver alone; 35 golden tests, and `examples/test-module.pl`, a Test
module with `ok`, `is`, `isnt`, `is_deeply` and `done_testing`. The
oracle run without the referee turns every one of the import tests red.
Its breakages came after (`docs/briefs/step18d-mutations.py`): 24 ways
of breaking the parser's and the resolver's part, each caught by a test;
one was not at first, a module looked for after its list is read, and
t/6955 is the test it lacked.

## Step 18d: the fuzzer of modules writes imports (2026-12-02)

Stevan asked for it next. `modgen.py` marks subs `:export`, lists them
on a `use` and calls them bare, with nine mutations of what D350's rules
are about; `modrun.py` gives perl the referee
(`docs/briefs/fuzz/README.md`, "Imports"). 20,000 programs: 13,662 the
same as perl, 6,319 refused, 19 faults, none WRONG. It found nothing
the review had not.

## Step 20: the proposal, its review and its decisions (2026-12-03)

Stevan asked for step 20's proposal after 18d, then for its review, then
took every recommendation (D351 to D361). The proposal (`PLAN.md`, step
20) cut the step in 20a `tr`, 20b `split` and 20c `s///`, with `qr`,
`\Q$x\E` and named captures left for an outlined 20d; `$1` to `$9` and
`$&` in an `s///` replacement only (D352); `s///e` in, as one expression
(D353, moving a Cut row of `SURFACE.md`); a place on the left of a change
(D354); `s///` an expression, counted as a change (D355); `$_` and a
loop's variable left read-only (D360), which answers what
`DIFFERENCES.md` called the largest open question of the feel. Writing it
found T891 to T909 (`split`'s unseen limit in a list assignment, awk's way
for a string of one space, `split`'s empty-match rule against `/g`'s, the
place stored once at the end, a match inside `/e` changing `$1`, a `qr`'s
backreferences renumbered as text). Two readers who did not write it
reviewed it the same day (`briefs/step20-review/`, T910 to T938): every
finding stood when the proposer ran it again; among them `tr` on a number
(perl stores a string changed or not, and an identical table never),
`s///r` that finds nothing (the value as it is), a sub made in `/e`
reading `$1` when called, `$1[0]` an element of `@1`, and two bugs of perl
5.42's, refused (a `tr` across U+0100, `split`'s count with a group given
back). Models of the proposal held to perl: `s///g` over 20,000 patterns,
382,468 lines, no difference; `split` 37,970 cases and `tr` 22,000, none
but perl's own bugs. `claims20.py`, 95 rows, all as said.

## Step 20a: tr (2026-12-03)

Built at Stevan's word the same day (`PLAN.md`, "20a, as built"; D351 to
D362). `tr` and `y` with `c d s r`; the lists a table of ranges made as the
program compiles (`compiler/src/trans.ts`), two runtime functions, the
count and the new string (`runtime/trans.c`); a change worked out once and
stored always, counted as `++` of its place for D17, D69 and D76. 74
golden tests (t/8800 to t/8893: 17 `same`, 6 faults, 47 refusals, 4 from
`t/models/trans.py`, 480 cases), t/5467 now `same`; 41 breakages, each
caught. The census: the 40 probes that met `tr` first moved, 25 SAME, 1
LOUD, 14 refused by other decisions; **1,667 SAME, 198 LOUD, 259 REFUSED,
4 UNJUDGED, no WRONG**. One of them showed that D361's words claimed perl
warns of a `tr///r` alone after an assignment, where perl is silent; the
words were mended (D362).

## Step 20b: split (2026-12-03)

Built at Stevan's word after 20a (`PLAN.md`, "20b, as built"; D356,
D357, D359, D363). `split` with a pattern written out, awk's `' '`, a
string no pattern reads, `//`, `^` alone as `/^/m`, an Int limit, perl's
unseen limit of a list assignment, its count where one value is wanted
and from a sub; `runtime/split.c`, perl's walk on step 19's matcher. The
build found a WRONG of its own before it was committed (the unseen limit
missed through brackets) and T939 (`split "," . "", $s`, refused). 46
golden tests (t/8900 to t/8921 and t/8940 to t/8961) and 3 from
`t/models/split.py` over step 19's model of the matcher (480 cases); 30
breakages, two not caught at first and closed (one by t/8921, from 3,000
generated splits). The census: 29 probes moved, 19 SAME; **1,686 SAME,
199 LOUD, 239 REFUSED, 4 UNJUDGED, no WRONG**.

## Step 20c: s/// (2026-12-03)

Built at Stevan's word after 20b (`PLAN.md`, "20c, as built"; D352 to
D355, D360, D361, D364). `s///` with `/` or brackets, `g i m s x e r`; the
replacement a string with `$1` to `$9` and `$&` in it, a key or an index
too; `/e` as one expression; the place worked out once and stored once,
only when something was replaced; the count or false, and `/r`'s copy.
`runtime/subst.c` finds every match at once into a list a slot holds,
and the generated code drives the loop. The build found an element made
before it was read (a frozen array faulted for an `s///` that replaced
nothing, mended before any test), T940 (a slash after a `tr` refused as
a pattern), `$h{$1}` refused by the string's rule (taken, D364), D353's
reason not perl's for a `split` or a `tr` in `/e` (refused still, with
true words), and a claim of its own that `claims.py` refused. 84 golden
tests (t/9000 to t/9024, t/9040 to t/9098) and 3 from `t/models/subst.py`
(480 cases), and t/5408, t/5468 and t/8886 made `same`; 46 breakages, two
not caught at first and closed. The census: 80 probes moved, 41 SAME;
**1,727 SAME, 200 LOUD, 197 REFUSED, 4 UNJUDGED, no WRONG**.

## Step 25a: gradual types on scalars, parameters, returns and fields (2026-12-03)

The proposal, with eight questions, perl's word on every candidate
syntax and what Chalk gives and does not; its adversarial review by two
readers (`briefs/step25-review/`, T941 to T955: no WRONG at the step,
four holes and eight gaps that would each be one at step 26); Stevan's
answers, each (a), D365 to D372; and the build, with D373 for what the
decisions left to it. The numbers were first D351 to D358 and T891 to
T904: step 20 landed on main with the same while this was being agreed,
and they were moved before the merge.

A type stands before a declared scalar, and `returns T` after a
signature; `curlyc --erase` makes each token of one blanks, and the
file is Perl. `compiler/src/types.ts`, a pass after the checker, gives
every expression a type from the tree and `names.ts`'s rows, and at
every place a scalar is written or a sub left accepts a subtype, has an
`Any` and a `Num` into an `Int` tested as the program runs, and refuses
the rest. The generator makes the tests and stops if one the checker
asked for is not made; `runtime/type.c` has two functions. A type is
the value's tag, and converts nothing.

perl referees an annotated test through its erasure, which the compiler
writes, so the oracle holds the erasure five ways (D371): to the file
itself, by perl, by the compiler's own run of it, by every file of the
tree read twice (`t/checks.py erasure`), and by perl on the unerased
file where perl takes it.

137 golden tests from `briefs/step25a-tests.py`: 23 annotated programs
(t/9200 to t/9222), three of them every result row over its edge
values under `CURLY_TYPE_CHECK_ALL`, which every test now runs under;
70 refusals (t/9240 to t/9309); 44 type faults (t/9310 to t/9353). 7
unit tests. 72 breakages, all caught, two only after tests were added
for them (a call's type from its sub's `returns`; an argument after a
list held by its place); six of the oracle's own checks broken, all
caught. The review of the build (`briefs/step25a-review/`) found one
hole, T956: a store through an undef typed variable made a container
in it, untested; closed where the runtime makes the container. It ran
under gcc, clang and both sanitizer runs for the step's tests.

`make test` found two mistakes of the builder's after the first build:
the oracle's regular expression did not read a nested `Maybe`, and a
row of `DIFFERENCES.md` was rated outside its section. No golden test
written before the step changed, and the census did not move: **1,727
SAME, 200 LOUD, 197 REFUSED, 4 UNJUDGED, no WRONG**.

Not done, and said: 25b (what is in a container), 25c (method calls,
which are `Any`, so a program of objects gets little past its fields
and signatures), 25d (narrowing by flow: a line read is a `Maybe[Str]`
and no `Str` in its own loop). The full suite under clang and the
sanitizers was not run after the step, only the step's tests; the
runtime's change is `type.c` alone. The step's Size line was not held
to the workbench's `MODELS.md`, which the session could not read.

## Step 25b-i: what is in a named container (2026-12-03)

The proposal for 25b, with what a stamp on every container costs a
program with no annotation measured (three runs: -1.0%, +1.3%, +0.3%
over seven benchmarks, one program moving 15% either way: not told from
nothing, bounded at about 5%); its adversarial review
(`briefs/step25b/review/`, T957 to T963), which found a hole in the
first text and argued two of its answers down; Stevan's answers, each
(a) as amended, D374 to D380; and the build of the first part, with
D381 for what the decisions left to it.

`my Int @a`, `my Str %h`, a slurpy `Int @rest`, `field Point @items`.
Every array's and hash's block is 16 bytes longer, a mask of tags and a
class, zero in a program with no annotation; a typed container is
stamped as its block is made; the runtime holds every store of a value
the container did not hold already to the stamp, in ten places, undef
passing always, and under `CURLY_TYPE_CHECK_ALL` every read, in
fifteen. A read of an element is a `Maybe[T]`, tested where it is
written at a typed place and refused through `?:`; a plain value
stored where it cannot go is refused.

65 golden tests from `briefs/step25b-tests.py`: 10 annotated programs
(t/9400 to t/9409), 25 refusals (t/9430 on), 30 faults (t/9460 on);
one more fault test of 25a's, and four of its refusals gone. 3 unit
tests. 44 breakages, all caught, one only after a test was added for
it (what `delete` gives). The review of the build
(`briefs/step25b/build-review/`) found no hole and three gaps, each
mended: five reads the knob did not hold, a role's stamp faulting in
`does`'s words, a typed slurpy's fault naming a default's line. It ran
the existing tests with every container given a type, and 600
generated programs against perl: none differed, none `internal:`.

The whole suite, 3,948 golden tests, under gcc, clang, and clang's
sanitizers twice (the collector's poison on and off): 0 failed, as
D380 asked. `make test` failed twice on the way and was right both
times: the oracle's own reading of which files are annotated did not
take a type before `@` and `%`, so perl was handed files unerased; and
four of the runtime's unit tests count the bytes a block holds. The
census did not move: **1,727 SAME, 200 LOUD, 197 REFUSED, 4 UNJUDGED,
no WRONG**.

Not done, and said: 25b-ii (`ArrayRef[T]`, agreed, D377); a type
inside a type; `docs/guts/page.html` does not draw the stamp;
`step25a-mutations.py` no longer matches the tree in five places, as a
record of its step may; and `my Maybe[Str] %h` is refused in the
lexer's words and not D375's.

## Step 25b-ii: a reference's type with its insides (2026-12-04)

`ArrayRef[T]` and `HashRef[T]`, as agreed in D377, under Stevan's
"Build step 25b-ii as agreed in D377"; D382 for what the decision left
to the build. The type of a reference is the stamp of what it points
at, exactly: `\@ints` of a `my Int @ints` is an `ArrayRef[Int]`, and
`[ ... ]` or `{ ... }` written at a typed place is a new container,
stamped and then filled, each element held as it is stored. A
reference of no known stamp is tested where it reaches the typed
place, by reading the stamp. Nothing of the runtime's blocks or stores
moved; `type.c` gained the test and its words.

66 golden tests from `briefs/step25b-ii-tests.py`: 8 annotated
programs (t/9500 to t/9507), 30 refusals (t/9530 on), 28 faults
(t/9570 on); one of 25a's refusals gone (t/9245), two tests' words
moved. 2 unit tests. 44 breakages: 42 caught at first, one after a
refusal test was added for it (a typed array's reference as a plain
`HashRef`), and one, that a `[ ... ]` at a typed place is proven to
the checker, shows in nothing a program prints and is held by a unit
test, broken by hand and seen red. Writing the tests found that `\@a`
was no plain value to 25a's rule of a call's arguments, so
`total(\@strs)` was a fault and not D379's refusal: it is one now
(D382.3).

The review of the build (`briefs/step25b-ii/build-review/`): no hole,
nothing WRONG, no `internal:`; 4,222 generated programs, every typed
place against every way of having a reference, none let in wrongly.
Two gaps, mended: the condition on an argument of a sub called by
name, which `LANGUAGE.md` had left out; and a refusal whose advice,
followed behind `?:`, led to a fault.

The whole suite, 4,013 golden tests, under gcc, clang, and clang's
sanitizers twice: 0 failed. The census did not move.

Not done, and said: a `[ ... ]` given to a method or among the pairs
of `new` is no typed place and faults at the typed parameter or field
(D382.1), the first thing to ask of 25c; a `[ ... ]` after an argument
that is a call is likewise made with no type; an element read through
a typed reference is an `Any`; a blank inside a type's brackets,
`Maybe[ Int ]`, is taken by the parser and not by the oracle's own
reading, which fails loudly on such a file (25a's); the step's Size
was not held to the workbench's `MODELS.md`, which the session could
not read; `docs/guts/page.html` still does not draw the stamp.

## Step 25a, mended (2026-12-04)

Two things 25b-ii's review and its own record had left. A blank inside
a type's brackets, `Maybe[ Int ]`, which the parser takes: the oracle's
own reading of where an annotation stands did not, and its check of
what an erasure blanked read a type word by word, so `t/checks.py
erasure` failed on such a file. Both read it now, the parser unchanged;
t/9223 holds it, and the check was seen red without the mend. And
`step25a-mutations.py`, six of whose rows no longer matched the tree:
matched again and run, two of them (a type before a slurpy parameter
with no name) having had no test, now t/9455 and t/9456 with 25b-i's.

## Step 25c: method calls, overrides, a requirement's return (2026-12-04)

Proposed, reviewed adversarially (`briefs/step25c-review/`, T964 to
T969), answered by Stevan, (a) to all seven as the review amended
them, D383 to D389, and built the same day; D390 for what the
decisions left. The review of the proposal moved no recommendation
and rewrote the rule under them: an override is not only a method a
class writes over one above it, a class coming by methods through
roles, readers and its parents, so D385 is a rule of the class as
composed.

A call through a receiver with a class's or a role's type has the type
its method declares, proven, because each class is held as it compiles
to what its parent and its roles declare, a return the same or under
it and a typed parameter exactly, and refused otherwise. A method the
receiver's written type has not is refused, never of `$self` or of
what `new` gives. Arguments, and the pairs of `NAME->new`, are held
where they are written, and a `[ ... ]` there is made with the stamp:
`Bag->new(items => [1, 2])` works, which 25b-ii had left. A role's
requirement may say what it returns. Nothing in the runtime: the type
pass, with the parser and `compose.ts` for the requirement, and one
test in the generator under the knob.

100 golden tests from `briefs/step25c-tests.py`: 12 annotated
programs (t/9600 on), 48 refusals (t/9630 on), 8 faults (t/9680
on), and D385's own table (t/9710 on), 16 rows of who declares a type
against who gives the class its method, each a program that keeps to
it, held to perl, and one that does not, refused. 4 unit tests. 48
breakages, all caught: two were not at first, one redundant code that
was taken out (a role's roles, which `compose.ts` names already), one
wanting a test (a value that is a field's name). One of 25b-ii's fault
tests is reworked, its fault being none now.

The review of the build (`briefs/step25c/build-review/`): no hole.
About 9,000 generated programs against D385, each that compiles called
through sixteen kinds of receiver under the knob: none `internal:`,
none differing from perl; every program of the tree with no annotation
gives the same C or the same refusal as before. One gap, mended: a
reader of a field with no type was told to "write returns T".

The whole suite, 4,116 golden tests, under gcc, clang, and clang's
sanitizers twice: 0 failed (clang and the sanitizers on the tree
before the last mend, which is one refusal's words). The census did
not move.

Not done, and said: a sub's own type (D389); `$class->new` and
`__CLASS__->new` hold no pair, so a `[ ... ]` there still faults at
the field; a type added below a declaration that has none is no typed
place to a call through the class above; no type says "the class I
was called on"; a role's field is named of the class at `new` and of
the role at its writer; the step's Size was not held to the
workbench's `MODELS.md`, which the session could not read.

## Step 25d: narrowing by a test (2026-12-04)

Proposed, reviewed adversarially (`briefs/step25d-review/`, T970 to
T975), answered by Stevan, (a) to all six as the review amended them,
D391 to D397, and built the same day; D398 for what the decisions
left. The review of the proposal moved no recommendation and rewrote
every rule: the first text reasoned about what runs before what inside
a test or an expression, five holes of one kind, and the text agreed
reasons about none. A test, an arm or a statement has a write of the
variable somewhere in it or has none.

A typed scalar variable has a narrower type where a test has shown
what it holds: in the block or the arm the test guards, in the
statement before a modifier, on the right of `&&` and `||`, and in the
rest of a block after a guard, up to the first statement that writes
it. The tests are `defined`, `isa` and `does` to what is under the
variable's type, the truth of a `Maybe` of an object or a reference,
and those through `!`, `&&` and `||`. A variable anything but its own
function's statements writes is never narrowed, nor a field, nor an
element. `$v //= E;` narrows when `E` is of the type. `while (my Str
$line = <STDIN>)` is the loop it reads as. All of it in the type pass,
with one test in the generator's `while`; nothing in the runtime.

142 golden tests from `briefs/step25d-tests.py`: 10 annotated
programs (t/9800 on), 38 refusals (t/9830 on), 4 faults (t/9880
on), and D397's own table (t/9900 on), 90 rows, 37 programs whose read
is narrowed, held to perl under the knob, and 53 whose read is not,
refused. 4 unit tests. 53 breakages, all caught: six were not at
first, each wanting a test (two of the annotated programs read their
narrowed variable only in arithmetic, where no narrowing is needed),
and one row was dropped as no breakage at all, its rule guarded twice.

The first build had a hole, which the review of the proposal's own
programs found within the hour of its being built: `if (defined $m &&
!defined($m = undef))` narrowed `$m`, the one write in the test being
a `defined` of an assignment, which D393 lets through. What the left
of `&&` says of a variable its right side writes is dropped (D398.1,
t/9837).

The review of the build (`briefs/step25d/build-review/`): no hole.
About 15,000 programs drawn at random, none `internal:` and none
differing from perl; every program of the tree through the compiler
before and after, none that compiled refused. Two gaps in what a
reader is told: a field's refusal now says a field is narrowed by no
test; and `defined $m or exit 3;`, which D394 has as a guard, the
parser refuses as it always did (D398.9, put to Stevan).

The whole suite, 4,258 golden tests, under gcc: 0 failed. Under clang
and clang's sanitizers twice, 4,257: 0 failed, on the tree before the
last mend, which is one refusal's words and one test. The census did
not move.

Not done, and said: `exit` after `or` and `and`; a variable captured
and tested in a closure, which would be sound to narrow (D398.7); the
knob's test of a narrowed read that is an item of a list (D398.8);
narrowing by the truth of a number or a string, in its true branch,
which would be sound and which D393 leaves out for what `if ($count)`
is taken to mean; a sub's own type (D389); the step's Size was not
held to the workbench's `MODELS.md`, which the session could not read.

## Steps 21c and 22d: files' names and directories; dates (2026-12-04)

Asked for by Stevan, "Lets finish off step 21 and 22", and built under
his standing instruction of 2026-11-27: D399 to D412 are the builder's
recommendations, each his to overturn.

21c (D399 to D406): the file tests `-e -f -d -s -z -r -w -x`, `unlink`,
`rename`, `mkdir`, `rmdir`, `opendir`, `readdir`, `closedir`. 22d (D407
to D412): `gmtime`, `localtime`, `sleep`, `floor`, `ceil`; `times` and
`use integer` cut. `runtime/dir.c` and `runtime/date.c`; in the
compiler, rows of `names.ts`, one word of the lexer for a file test,
and a builtin that gives a list where one is wanted (`lists`, in
`shapes.ts`).

The review of the two proposals (`briefs/step21c-22d-review/`), by a
reader who did not write them, with perl: six WRONG. Five are mended
(T978, T986 to T989): `-s` of an empty file is 0; `-s` of the file
stdout goes to; a failing test of a name ending in a newline; the
first `localtime`'s errno; `floor` and `ceil` an Int only below 10^15.
**One is not** (T990, D406): a write handle held only by a cycle is
closed by a collection and never by perl, so a program that then reads
the file, or asks its size, differs. It is 21b's hole, found here, and
this step gives it two more doors. Two mends are written out and put
to Stevan.

Tests: t/7100 to t/7224 and t/7250 to t/7294, 170, each `same`, `dies`
and `warns` test's output from perl. The breakages
(`briefs/step21c-22d-mutations.py`): 64, of which the first run caught
57; five tests were added for six of the rest, and one (`unlink` of a
directory) cannot be told on Linux, whose own answer is perl's. Two of
the added tests turn the collector's stress knob off: with a
collection at every allocation, the collections the step asks for
never close anything.

The whole suite, 4,423 golden tests: 0 failed under gcc, under clang,
and under clang's sanitizers twice.

The census: 1,734 SAME (from 1,727), 200 LOUD, 190 REFUSED, 4
UNJUDGED, no WRONG. The probes that gained are `sleep`'s and
`localtime`'s.

Not done, and said: T990; `-r -w -x` under more than one user is held
to perl by hand (`setpriv`), not by a test, the tests running as one
user; nothing here ran on a Mac, whose C library's `localtime` and
errno numbers are its own (perl there uses the same library); `stat`,
`chdir`, `glob`, the other file tests, refused by name (D399);
`errno.py` (D272) was rerun and holds for every test perl runs as it
is, but can no longer run the tests that need a referee; the step's
Size was not held to the workbench's `MODELS.md`, which the session
could not read.

## Step 21d: a file whose handle was dropped is not read back (2026-12-07)

T990 was put to Stevan with two mends. He asked for the exact one
proposed as a step of its own. It was: perl's counting of references
played out over the garbage at a collection, a handle a cycle holds
kept open. A prototype agreed with perl on 35 probes and 400 random
graphs. **Its adversarial review ended it** (`briefs/step21d/review/`,
187 probes, 30 WRONG): the count is not perl's when an earlier
collection swept the cycle (T997), and three families are WRONG with
no cycle at all, in the tree since 21b and not known: a `my` in an
`if`'s test, what a test made, a `die`'s value in its `catch` (T998 to
T1000). The proposal was rewritten round the other mend, answered "(a)
to all" (D413), and built.

What is built: a file whose handle for writing was dropped without
`close` is not opened again, to read or to write, or measured, until
the program ends; a file unlinked or renamed over is forgotten. Some
forty lines of `runtime/file.c` and `runtime/dir.c`.

Its cost was put to Stevan a second time, the build having shown what
the proposal had not: a sub that appends to a log and returns with no
`close` faults at its second call, where perl is right (T1001). He
kept it.

Tests: t/7300 to t/7349, 45 faults worked out by hand and right at
the first run, 5 `same`. 21b's seventeen tests of each way of
dropping a handle, which read the file back, are gone, and each way
is a fault test; nine tests that dropped a handle by the way close
it. Breakages: 13, all caught, one after a test was added. The
runtime's own test shows what no program can: the file is written at
the collection.

The whole suite, 4,457 golden tests: 0 failed under gcc, under clang,
and under clang's sanitizers twice; the unit tests, 199, under gcc and
clang; `make checks`. The census did not move (1,734 SAME, no WRONG).
Not run on a Mac.
