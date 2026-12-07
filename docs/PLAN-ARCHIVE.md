# Plan archive

The accounts of the built steps of `PLAN.md`: proposals, reviews and "as built" sections, moved here verbatim on 2026-11-29 (D322). `PLAN.md` keeps a stub for each and the full text of what is still open.

### 0. Scaffold: `say 42;` (done)

Referee: perl. Size: medium; large for `t/checks.py oracle`, which is
new and which everything after leans on.

Decisions: D3, D10, D12, D13, D16, D23 (the range of a literal), D25,
D28, D29, D30, D31, D32, all made. Traps: T24.

**Done, 2026-11-24**, by Fable 5.2, as written below, and with these
differences and findings:

- **perl 5.42 agrees with every statement these documents make about
  perl.** `docs/briefs/claims.py` holds each as a program (184 of
  them, the traps included) and reruns them; under 5.38.2 the same
  programs differ only where `TRAPS.md` had said they would. Three
  rows were corrected: T71 (5.42 prints `x's`), and T45 and T67, whose
  `use utf8;` has to be on a line of its own (T73).
- **Four traps were found**, T72 to T75. T72 was a WRONG in this
  step's own language (a line that starts `#!`), so it is refused, by
  a default: **D33, for Stevan to confirm.** T73 is step 3's and T74
  step 15's. T75 (`use v5.42#c`) is a program perl doesn't compile,
  and is refused.
- **Two adversarial reviews**, each by a reader who hadn't written
  the thing and had perl, as the working rules ask of a large step.
  One was given the definition of this step's language: it found T75
  and the half of T72 that a `# line 1` comment opens, both of which
  the compiler as first committed got wrong while every test passed.
  The other was given the oracle check and asked to get a wrong test
  past it, and did, sixteen ways. The worst: `PERL_HASH_SEED=1` to `8`
  are nearly one seed to perl, so the eight runs D10 asks for were
  catching far less than eight would. The check now uses seeds of the
  full width; what else was cheap is closed, and the rest is listed in
  `TRAPS.md`, "The checks themselves", by the step that owns it.
- **Golden tests 006 to 009** beside the six planned: a `#!` first
  line, a character past ASCII, a `#!` line after `# line 1`, and a
  comment hard against the version.
- **The fixtures in `t/checks/`** are forty, not six, and every rule
  of the check was broken on purpose to see a fixture go red.
- **A `fault` test must compile under perl in silence**, where D10
  says only that perl compiles it: a warning as perl compiles is a
  refusal (D15), so such a program is no fault test.
- **`# limit: seconds`** is a header the plan didn't have: the fixture
  that never ends under perl would otherwise cost every `make test`
  ten seconds.
- **The generated C doesn't set the context's line**: nothing can
  fault, so nothing could test it. Step 1 does, with its first fault.
- **The table of names holds `use` and `say`**, not yet every name
  perl knows (D21): that list is step 8's, where a sub could take one.
- **Kept from the workbench**, beyond what was listed: `exp/` (its
  experiments, which `MODELS.md` cites), `tools/decisions/` (`make
  decisions` works on this log), and `docs/briefs/`.

- **Start from the workbench template**: this branch holds only these
  documents, so bring `main`'s tree (af8e3a3) in under them (`git
  checkout origin/main -- .`, then restore these documents where the
  two collide: `CLAUDE.md`, `README.md`, `docs/DESIGN.md`,
  `DECISIONS.md`, `PLAN.md`, `LANGUAGE.md`, `BACKGROUND.md`; merge
  `t/README.md` as it says; keep the workbench's `PROCESS.md`,
  `MODELS.md` and `REPORT.md`), rename `lang` and `langc` to `curly`
  and `curlyc`, and remove the calculator: `reader.ts`,
  `sexp.ts`, its `codegen.ts`, `t/0*.lang`, `t/models/*.py`,
  `t/referee/`, the calculator's decisions and plan. Keep `t/run.sh`,
  `t/checks.py`, the `Makefile`, the driver and `runtime/` as
  shapes to rewrite.
- **The toolchain.** Node 22.18 or later; `cc`, and clang for `make
  golden-clang` and `make sanitize`; **perl 5.42** as `CURLY_PERL`
  (default `perl`). The cloud machine's perl is 5.38.2, so 5.42 has
  to be installed there: from cpan.org's source, which the machine
  can reach, by the environment's setup script (`CLAUDE.md`'s
  Toolchain has it). **Then rerun every "perl prints" in these
  documents and every row of `TRAPS.md` under 5.42**, before anything
  is built: they were run under 5.38.2. A row that differs is
  reported to Stevan, with both outputs, and corrected in the
  document that holds it. `TRAPS.md`, "The checks themselves", lists
  where the two versions are known to differ; look there first, and
  at whether a program's own `sub trim` or `sub ceil` is still called
  under `use v5.42` (it must be refused either way: D21).
  `make doctor` prints each tool's version and fails on a perl that
  isn't 5.42 with 64-bit integers and doubles (`perl -V:ivsize
  -V:nvsize`, 8 and 8).
- **The language at step 0.** A program is `use v5.42;` and then any
  number of `say N;`, where `N` is a decimal integer literal from 0 to
  9223372036854775807, written without a leading zero (`010` is 8 in
  perl, and `08` doesn't compile: T24). `#` starts a comment. That is
  all.
- **The lexer**: the whole file, a line and column (in code points) on
  each token; white space, comments, decimal integers, words, `;`,
  the version literal. A byte that isn't ASCII is a refusal for now
  (D16; step 3 brings `use utf8`).
- **The parser, the tree, the checker, the code generator**: each a
  file, each as small as the language. The generated C is one
  statement per `say` (D31).
- **The runtime**: the two-word value (D25), `rt_say`, the context
  that everything takes (D28), the fault path (D13): flush stdout,
  `fault: MESSAGE at FILE line N.` on stderr, exit 1. Nothing can
  fault yet; the path is built and unit-tested from C.
- **`t/run.sh`**: the workbench's, for `.pl`, and for the kinds: a
  `refused` test must fail to compile, and its `.expected` is the
  compiler's stderr and `exit: 1`.
- **`t/checks.py oracle`** (D10): for each test, by kind, as D10
  says. For `same`: `$CURLY_PERL -c FILE` with nothing on stderr, then
  `PERL_HASH_SEED=1` to `8`, `$CURLY_PERL -CSDA FILE`, each with empty
  stderr, the eight stdouts and statuses equal, and equal to the
  `.expected`. For `fault`: perl compiles the file, and the compiled
  binary's stdout alone is the start of perl's, with a time limit on
  perl. perl and the compiler are given the same path, from the
  repository's root. Then **make each check fail on purpose once** and
  keep those as the check's own tests, in `t/checks/`. The step-0
  language can't fault or warn, so these fixtures are not compiled
  programs: each is a Perl file (all of Perl is allowed in them) and
  a file standing for what a binary printed. One has a wrong byte in
  its `.expected`; one warns under perl; one prints a line perl
  doesn't before its fault; one perl can't compile; one never ends
  under perl; one prints unsorted keys.
- **Headers** (`# kind:` and the rest) are comments anywhere before
  the first statement, before `use v5.42;` too, since test 002 has no
  such line.
- **Golden tests**: 000 `say 42;`. 001 several lines: `say 0;`, the
  largest Int, a comment between. Both `same`. 002, `refused`: a file
  without `use v5.42;`. 003, `refused`: `say 9223372036854775808;`
  (perl prints it, as an unsigned; the language has none, D23). 004,
  `refused`: `say 010;`. 005, `refused`: `say 08;`.
- **Unit tests**: token positions; each refusal's message and position.
- **Documents**: `LANGUAGE.md` begun; `CLAUDE.md`'s Status, Toolchain
  and Commands; this heading marked done.
- Leave out: negative numbers (a unary minus, step 1), any other
  statement, any other literal, strings.

### 1. Integer arithmetic (done)

Referee: perl. Size: large for the model, medium for the build once
the model and its tests are red.

Decisions: D23 (the Int half), D13, D15 and D21 (the refusals below).
Traps: T25, T27.

**Done, 2026-11-24**, by Fable 5.2, as written below, and with these
differences and findings:

- **The model and perl agree on every line**: `t/models/arith.py`
  writes 10,592 lines over 58 edge values, and perl 5.42 prints the
  model's answer for each. It was committed red, before any code.
- **A test an operator** (010 to 014), not one test: gcc at `-O1` took
  36 seconds over the 10,592 statements as one C function. For the
  same reason the driver now compiles the runtime at `-O1` and the
  program's own C at `-O0`: the suite takes about six seconds.
- **Twelve fault tests** (015 to 026), at the edges of each operator,
  not one for each kind: a pair that should fault and doesn't is a
  WRONG that only a fault test can show.
- **T76 was found** probing the step's grammar: `say (1 +` with its
  bracket closing on a later line makes perl warn, so `say`, one
  blank and a bracket must end on its line. `say(...)` needn't.
- **D34, a default: a fault names the line its statement starts on**,
  as perl's own messages do. For Stevan to confirm.
- **The table of names has perlop's whole table** (25 rows, from
  5.42's own `perlop.pod`), and the lexer takes the longest operator
  in it: `--`, `**`, `<=>` and the rest are refused as the operators
  they are to perl, by name.
- **A very long or deep expression** (some thousands of terms, or of
  brackets) stops the compiler with a message and exit 2: its passes
  walk the tree by recursion. perl takes them. A limit to lift when
  a program meets it.
- **The oracle's `fault` half met real tests** and was failed on
  purpose: with overflow wrapping in silence, ten tests fail it.
- **An adversarial review of the step's language** found nothing: no
  program the definition accepts that perl treats otherwise, over
  about 1.2 million statements and half a million programs, many of
  them every string of up to seven fragments after `say`. The
  reviewer wrote its own model of the definition to do it, and **the
  compiler was then run against that model**, a second implementation
  nobody here wrote: the same 20,304 programs accepted of 1,271,555,
  the same output, the same faults (`docs/briefs/step1-review/`).
  What the review did note: perl prints an Int on some lines where
  the language faults (`say 0 * (9223372036854775807 + 1);` prints
  0), which D12 allows; and perl takes expressions a million terms
  long or brackets deep, where the compiler stops at some thousands.

- `say EXPR;` and `say(EXPR);`, where an expression is an integer,
  `( )`, unary `-`, and binary `+`, `-`, `*`, `%`, with `perlop`'s
  precedence and associativity. The precedence parser arrives here,
  with the whole of `perlop`'s table in `names.ts` though only these
  rows are live.
- **`say (1 + 2) * 3;` is refused** (T25): perl takes the brackets as
  `say`'s whole argument list and prints 3, with a warning. `say`,
  then brackets, then an operator is a refusal; `say((1 + 2) * 3);`
  and `say 3 * (1 + 2);` are fine, and so is `say +(1 + 2) * 3;`,
  which is 9: unary `+` is in from this step, as perl's own way of
  saying the bracket isn't an argument list. `--` and `++` are tokens, and
  refused (T27): `say --5;` doesn't compile in perl, and `say - -5;`
  is 5.
- **Faults**: a result outside Int is `integer overflow`; `% 0` is
  `modulus by zero`. Each is where perl would print something else (a
  float, an unsigned) or die.
- **The oracle's seeds** are eight of 64 hex digits (step 0 found
  that 1 to 8 are nearly one seed). Nothing in this step has a hash,
  so nothing here depends on them.
- `%` takes the sign of its right operand: `-7 % 3` is 2 and `7 % -3`
  is -2 (run under perl; C's `%` is the other rule, so the runtime
  can't just use it).
- **`t/models/arith.py` first**, red before any code: the four
  operators over the values that find the edges (0, 1, -1, 2^31,
  2^32, 2^53 and its neighbours, 2^63 - 1 and -2^63 built by
  subtraction, and what multiplies to just inside and just outside).
  (`docs/briefs/arith-review.py` is the script a review used to check
  this against perl: a starting point for the values, not the model.)
  From Python's integers and the definition it writes one `same` test
  of every pair whose result is an Int, a line each, every line
  written `say(EXPR);` (T25: an expression that starts with a bracket
  would otherwise be read as `say`'s arguments), and one `fault` test
  for each kind of fault. A review ran this model's shape against
  perl: 6,286 lines, all agreeing. Then `t/checks.py oracle` holds perl to
  the same answers: two derivations, and neither is the compiler's.
  Where the model and perl disagree, stop and report; that is a
  finding about D23, not a test to fix.
- **By hand**: precedence and associativity (`2 - 3 - 4`, `2 + 3 * 4`,
  `-2 * -3`, `2 * (3 + 4)`), a fault after output (the lines before it
  are printed, D12), `refused` tests for a missing operand, an
  unbalanced bracket, `say (1 + 2) * 3;` and `say --5;`.
- **The tree** (`compiler/src/ast.ts`) gets its shape here, since
  this is the first step with expressions. Start from the vocabulary
  of Crayon's `lib/Crayon/AST.pm` (`BACKGROUND.md`), with a position
  on every node, a flag for brackets that were written (T25, and list
  against scalar assignment later, need it), and none of its
  conflations: `return` is not loop control, a slice is not a
  subscript, a call through a reference is not a method call.
- **A fault's line**: the generated C stores each statement's line in
  the context (`cx->line`) before the statement, which step 0 left at
  0 since nothing could fault. The first `fault` test is also the
  first real use of the oracle check's `fault` half, which has only
  met fixtures: break it on purpose once (`t/checks/README.md`).
- **Runtime**: `rt_add`, `rt_sub`, `rt_mul`, `rt_mod`, `rt_neg`, each
  checking its operands' tags (nothing but an Int can reach them yet;
  the check is there for step 2) and overflowing by the compilers'
  builtins. The workbench's lesson applies as written: never a
  variable and the call that sets it in one argument list. `make
  golden-clang` and `make sanitize` before calling it done.
- Leave out: `/` and `**` (they give Nums, step 2), `++`, bit
  operators, hex and other literals, the smallest Int as a literal
  (`-9223372036854775808` is a minus applied to a refused literal;
  write `-9223372036854775807 - 1`).

### 2. Num, division, `**`, numeric literals (done)

Referee: perl. Size: large.

**Built 2026-11-24**, by Fable 5.2, as agreed below, and with these
differences and findings:

- **The model and perl agree on every line**: `t/models/num.py` writes
  040 to 047, about 14,600 lines over the edges, and perl 5.42 prints
  the model's answer for each; 048 to 074 fault once each. Committed
  red, before any code.
- **A line with `**` is in a test only if no last bit can change what
  it prints** (the answer one double up and one down prints the same),
  so that another machine's `pow` can't fail a test here.
- **The runtime was broken 22 ways on purpose, and three got through
  the first time**: a power of two as an Int where it must be a Num,
  the `**` test off by one at 65 bits, and a negated zero losing its
  sign. Each was a hole in the tests, not the runtime. The model has
  the missing edges now (a base of every number of bits, with the
  power on each side of 64; `1024 ** 5`), and
  `runtime/tests/zero.c` tests the sign of a zero from C, since no
  program can see it until `atan2` comes (T79). All 22 are caught.
- **Test 039 is retired**: it refused `**`.
- **The driver links `-lm`.**
- Not done here, and noted where it will be needed: a negative zero
  given to `atan2` or `%g` (T79; steps 16 and 22).
- **The adversarial review of the definition** (about 3.7 million
  statements against a model of its own) found one program the
  compiler accepted and perl refuses: a decimal literal of more than
  250 characters, which perl stops at with `Number too long` (T91).
  Refused now; test 093. And it **refuted the claim this step rested
  on**, that a number's past shows in two places only: an Int of 2^53
  or more that a double holds exactly, once used as a float, adds to
  a whole Num as a float (T92). Nothing built is wrong by it, there
  being no variables; step 3's proposal carries the amendment to D35
  (its Q7), and `--` on a Num is step 5's to settle (T93).

**Proposed 2026-11-24, and agreed the same day: Stevan took the
recommendation on each of the five questions below, which are now D35
(the rule, Q2), D36 (Q1), D37 (Q3) and D38 (Q4); Q5's names stand as
proposed.** The text is kept as it was proposed, questions and all,
since it is the reasoning. Everything here about perl was run under
5.42.0, and the scripts are kept:
[`briefs/step2-perl-numbers.py`](briefs/step2-perl-numbers.py) (every
operator over every pair of 147 edge values, 129,801 operations),
[`briefs/step2-history.pl`](briefs/step2-history.pl) (where a number's
past shows), [`briefs/step2-literals.py`](briefs/step2-literals.py)
(reading and printing a float), and `briefs/claims.py`.

Decisions it settles: D23 in full. Traps: T35 to T37, T40, T62, and
T77 to T82, found writing this.

#### The picture

A number is an **Int** (64 bits, signed, exact) or a **Num** (a
double). That much is D23. What this step has to say is which of the
two each operation gives, and D23 has already answered: whichever
perl gives. So the work was finding perl's rule. It is in perl's
source, and it is one question asked of each operand:

```
 Int ............................ integral      42, -7, 2**63 - 1
 Num, whole, below 2^53 ......... integral      3.0, 1e3, 1e15, 6 / 2
 Num, anything else ............. not           1.5, 0.1, 1e16, 2**62
```

**perl works on whole numbers, exactly, when both operands are
integral, and on doubles otherwise.** A float that happens to be whole
is quietly treated as an integer, up to the point (2^53) where a
double stops being able to hold every integer. That is why `1e15 + 1`
is `1000000000000001` and `1e16 + 1` is `1e+16`, and it is the whole
of what looked arbitrary in D23.

Following it has a price, which D23 named and this step measures. A
value in perl carries a mark of having been used as an integer, and
[`step2-history.pl`](briefs/step2-history.pl) tried 17 earlier uses
and 31 later looks on 41 values to find where the mark shows. **Two
places, and no others**: a whole Num from 10^15 to 2^53 - 1 prints as
`1e+15` before and `1000000000000000` after; and the negation of a
Num zero is a negative zero before and a plain zero after, which only
`atan2`, `sprintf("%g")` and a negative power can see (T79; steps 16
and 22). The language's values carry no mark, so it faults in the
first place (Q1) and will in the second when those builtins come.

#### The rule

| Operator | Both operands integral | Otherwise |
|---|---|---|
| `+` `-` | Exact. An Int, or `integer overflow` | The doubles, added: a Num |
| `*` | Exact, and an Int if it fits. If not: two Ints overflow, and so does an answer from 2^63 to 2^64 - 1 (perl's unsigned integers, Q2); past that the doubles are multiplied, a Num | The doubles, multiplied: a Num |
| `/` | The doubles, divided: a Num, so `6 / 2` is the Num 3. One exception: an Int past 2^53 that the right operand divides exactly gives the exact Int | The doubles, divided: a Num |
| `**` | For a whole power, 0 or more: a base of 0, 1, -1 or plus or minus a power of two gives a Num, exact; any other base gives the exact Int when (bits in the base) times (the power) is at most 64; otherwise as on the right | C's `pow`: a Num |
| `%` | As step 1 | Each operand is cut to its whole part, which must be an Int, and then as step 1: `10 % 3.7` is 1 |
| unary `-` | An Int: negated, or `integer overflow` for -2^63. A Num: its sign changed | |

`/` and `%` by zero fault, as perl dies. A Num is always finite: a
result that isn't faults (Q3). Precedence is perlop's: `**` binds
tighter than unary minus and groups from the right, so `-2 ** 2` is
-4, `2 ** 3 ** 2` is 512, and `2 ** -1` is 0.5.

`briefs/step2-perl-numbers.py` has this rule written out from these
words (`language`), beside a model of perl's own code (`model`), and
runs both against perl: the model of perl agrees with perl on all
129,801 operations, and wherever the rule gives a value, perl gives
the same value of the same kind. Step 1's programs mean what they
meant: two Ints are always integral.

What perl prints, and what the language does (each line was run):

| Program | perl prints | The language |
|---|---|---|
| `say 7 / 2; say 6 / 2;` | `3.5`, `3` | the same |
| `say 0.1 + 0.2; say 1 / 3;` | `0.3`, `0.333333333333333` | the same |
| `say 1e3 + 1; say 1e15 + 1; say 1e16 + 1;` | `1001`, `1000000000000001`, `1e+16` | the same |
| `say 10 ** 15; say 2 ** 10; say 2 ** 0.5; say 3 ** 40;` | `1000000000000000`, `1024`, `1.4142135623731`, `1.21576654590569e+19` | the same |
| `say 18014398509481984 / 2; say 9223372036854775807 / 2;` | `9007199254740992`, `4.61168601842739e+18` | the same |
| `say 1e10 * 1e10; say 5e9 * 5e9;` | `1e+20`, `2.5e+19` | the same |
| `say 5_000_000_000 * 5_000_000_000;` | `2.5e+19` | `integer overflow`, as D23 has it: two Ints |
| `say 1e10 * 1e9;` | `10000000000000000000` | `integer overflow`: perl's answer is an unsigned integer (Q2) |
| `say 9223372036854775807 + 1.0;` | `9223372036854775808` | `integer overflow`, the same way |
| `say 1e15; say 2 ** 50; say 4000000000000000 / 2;` | `1e+15`, `1.12589990684262e+15`, `2e+15` | a fault at `say`: each is a whole Num in the window (Q1). `say 1e15 + 0;` prints `1000000000000000` in both |
| `say 1e16; say 2 ** 62;` | `1e+16`, `4.61168601842739e+18` | the same: past 2^53 perl never takes a Num for an integer |
| `say 9**9**9; say 1e308 * 10;` | `Inf`, `Inf` | `float overflow` (Q3) |
| `say (-8) ** 0.5`, bracketed | `NaN` | `not a number` (Q3) |
| `say 1 / 0; say 1.5 / 0.0; say 0 / 0;` | dies, each | `division by zero` |
| `say 10 ** 4611686018427387904;` | `0`, and `9 **` the same is `1` | `float overflow`: perl's test for "fits in 64 bits" wraps (T77) |

#### The questions

**Q1. Where a whole Num faults when it is made a string.** D23 says
"10^15 or more". The measurement says the past shows only from 10^15
to 2^53 - 1: at 2^53 and beyond perl never treats a Num as an
integer, so `say 1e16` and `say 2 ** 62` print one way always.
(a) **Recommended: fault from 10^15 up to, not including, 2^53**
(9007199254740992). It agrees with perl on everything D23's line
would have faulted needlessly. (b) As D23 has it, 10^15 or more:
one bound to remember instead of two, and `say 1e16` faults.
Either way `+ 0` is the way through, in perl and here: it makes the
Int. The message needs your ear; proposed: `fault: a whole float this
size prints two ways in perl (add 0 to print the integer)`.

**Q2. Overflow with a Num in it.** D23 settled two Ints: overflow
faults. With a Num among integral operands, perl's exact answer can
still leave the Ints, and then: from 2^63 to 2^64 - 1 perl keeps an
exact unsigned integer, which the language doesn't have, so that has
to fault; beyond, perl multiplies the doubles and gives a Num.
(a) **Recommended: as the table has it.** `1e10 * 1e10` is `1e+20`,
as a float program expects, and `1e10 * 1e9` faults, which is odd
but narrow and loud. For `+` and `-` the table is simpler than perl
(any answer outside the Ints faults): the case needs an Int within
2^53 of either end. (b) Fault whenever whole-number arithmetic
leaves the Ints, Num or not. One sentence instead of three, and
`1e10 * 1e10` and `1.5e10 * 1e10` fault, since both are whole.

**Q3. Infinity and NaN.** perl has both as values, prints `Inf`,
`-Inf` and `NaN`, and gets them silently from `9**9**9`, `1e308 *
10`, `0 ** -1`, `(-8) ** 0.5`, and the literal `1e400`.
(a) Values, as perl. Then every later step owes perl's answers for
them: `NaN <=> 1` is undef, `-7 % (9**9**9)` is `Inf`, the strings
`"inf"`, `"nan"` and `"Infinity"` are numbers, and a negative zero
shows through `0 ** -1` (T79).
(b) Infinity a value, NaN a fault. Keeps `my $min = 9**9**9;`, the
idiom for "larger than anything". Needs `0 ** -1` to fault as a
division by zero, and `%` to refuse an infinity.
(c) **Recommended: both fault. A Num is finite.** `float overflow`
for a result too large, `not a number` for one with no real answer,
and a float literal too large for a double is refused. It is what
the Ints already do at their ends, it removes a family of perl's
oddest answers from every later step, and it costs the `9**9**9`
idiom, loudly. (perl 5.40 has `inf` and `nan` builtins of its own;
both are still experimental and warn, so neither is a way round.)

**Q4. Which literals.** In, as perl has them: `1.5`, `.5`, `1e3`,
`1.5e-3`, `1E3`; hex, binary and octal as `0x1F`, `0b101`, `0o17`,
in either case, up to 32 bits (past that perl warns `non-portable`,
so D15 refuses); `_` between two digits (`1_000`, `0xff_ff`; perl
warns of any other: T82). Two cuts proposed:
- **Octal by a leading zero, `017`: cut.** It is the trap T24 was
  written about (`010` is 8), `0o17` says it plainly, and a leading
  zero then stays the refusal it is today. `SURFACE.md` has it In.
- **`1.`, a point with nothing after it: cut.** `.5` stays. Nobody
  writes `1.` on purpose, and from step 3 a dot after a number is
  concatenation (`say 1.5 .5;` prints `1.55`: T78).
Also refused, with nothing to choose: a hex float (`0x1p3`: Later
in `SURFACE.md`); a number hard against a dot or another number
(T62, T78); a digits-only literal past 2^63 - 1, which perl turns
into an unsigned integer and then a float in silence (T81): write
`1e19`.

**Q5. The faults' names.** `integer overflow` (also for the
unsigned band of Q2), `division by zero`, `modulus by zero` (step
1's), `float overflow`, `not a number`, `modulus of a number outside
the integers` (for `1e20 % 7`: perl has an answer, by another
route), and Q1's. Say if any should read otherwise.

#### How a Num prints

As perl prints it, which is C's `%.15g`: `0.1 + 0.2` is `0.3`, `1e21`
is `1e+21`, `1 / 3` is `0.333333333333333`, `3.0` is `3`. A zero
prints `0` whatever its sign. perl reads a decimal literal to the
correctly rounded double, as C, Python and JavaScript do
(`briefs/step2-literals.py`: 60,029 literals, no difference in the
reading or the printing), so the compiler reads it with JavaScript's
own and writes the double's bits into the C.

#### The build, once the questions are answered

- **`t/models/num.py` first, red before any code**: the rule above
  from Python's integers and floats (and C's `pow`, through
  `ctypes`), over the edges, a test an operator as `arith.py` does,
  and a fault test for each kind of fault at each edge. The oracle
  holds perl to the same answers. `briefs/step2-perl-numbers.py` is
  its starting point and is not it.
- **An adversarial review of this proposal** before the build, as the
  rules ask; and the compiler held to the reviewer's model, as step 1
  was.
- **Lexer**: the numeric literals, each a token with its text; the
  refusals of Q4. **Tree**: a `num` node beside `int`. **Names**: `/`
  and `**` live, in the rows they already have. **Checker**: a
  literal's range. **Code generator**: a Num literal as its 64 bits.
  **Runtime**: the Num tag; `rt_div` and `rt_pow`; each of step 1's
  operators asking the one question; `rt_say` for a Num; the faults.
- **By hand**: precedence and grouping of `**`; every literal form;
  each refusal; the lines of the table above as tests.
- **One risk to watch on the Mac**: `**` with a fractional operand is
  the C library's `pow`, and two libraries can differ in the last
  bit. perl and the compiled program use the same one on the same
  machine, but the `.expected` files are written on this one. `+ - *
  /` are exact by IEEE and can't differ.
- Leave out: comparison (step 4), strings as numbers (step 3),
  `int`, `sqrt`, `abs` and the bit operators (step 22), `++`.

### 3. Strings (done)

Referee: perl. Size: large.

**Built 2026-11-24**, by Fable 5.2, as agreed below, and with these
differences and findings:

- **The model first, and perl agreed with it almost everywhere.**
  `t/models/str.py` writes 100 to 116 (about 15,000 lines: every
  operator over strings and numbers at the edges of D40, every way of
  writing a number in a string, `substr` and `index` over every
  position, the rest) and 62 programs that fault once each. perl 5.42
  printed the model's answer for every line but one family, below.
  The compiler passed all of them the first time it ran.
- **`substr` has a second way to be outside its string** (T96): a
  piece that starts and ends before the beginning. perl warns, so it
  faults; the proposal had only the start past the end. The model
  found it, 90 lines of 995.
- **Five more refusals and faults than the proposal had, each because
  perl warns or answers with garbage**, found by the model's tests
  and by writing the hand tests: a sign after a named unary operator
  that perl calls ambiguous, `length - 5` (T94); `\x` with one hex
  digit, and an octal escape cut short by an 8 or a 9 (T95); a count
  or a character's number below zero before it is cut, `"a" x -0.5`
  (T98); a whole number wanted that isn't an Int once cut, where
  perl's `substr("abc", 0, 1e30)` is `ab` (T97). And one refusal of
  taste: a backslash before a tab or the end of a line. D41 to D44
  carry them.
- **One thing the proposal's table had and the first rule didn't**: a
  string of the digits of -2^63 is that Int. The evidence script holds
  under every past without the special case that had faulted it.
- **`-CSDA` is gone from the oracle** (D39), and three fixtures in
  `t/checks/` go red if it comes back: it was put back on purpose to
  see them fail.
- **The lexer keeps its own count of where it is**: after a value a
  dot is an operator and `x` is one. D29 has the parser tell the
  lexer; the token before says the same, until `/` can begin a
  pattern.
- **Strings are on the heap and never freed** while the program runs:
  a list of blocks on the context, released at the end and at a
  fault, so the sanitizers find nothing left. Step 7 brings the
  collector.
- **Test 092 changed sides**: `say 1.5 .5;` was refused and is now
  perl's `1.55`.
- **The runtime was broken 70 ways on purpose** (kept:
  `briefs/step3-mutations.py`). Eight got through. Six were holes in
  the tests, each closed by a fault test (180 to 186): a fault that
  never happens is invisible to a test of what prints, so every fault
  needs a test of its own at its edge. Two changed nothing a program
  can see, and one of those was a condition that could never be
  false, since removed.
- **The adversarial review of the definition** was run beside the
  build, by a reader with only the proposal's words and perl, who
  wrote a model of its own: 2.9 million statements with literal
  operands (no disagreement in arithmetic at all: where the rule
  doesn't fault, its answer is perl's), 1.2 million random statements
  over the whole grammar, and 82 million cases of one value used two
  ways. Twelve findings. Eight the build had met already (T94 to
  T98). Four it had not, and each is fixed, with a test: `say ("(");`,
  where perl counts the bracket in the string and warns (T100);
  `say(("a") x 3)`, a list to perl (T101, refused until step 9); a
  string like `"1.99999999999999999"` where a whole number is wanted,
  which perl cuts to 1 or to 2 by its past (T103: **the claim that a
  value's past shows nowhere the rule doesn't fault was refuted again,
  in this one place, and holds on the 82 million cases with it
  closed**); and a sign on the line below a named unary operator.
- **One finding was a question, T102, and is D46 now.** perl works a
  constant `x` out as it compiles, so a count too large for memory
  stops perl before the program starts, having printed nothing, where
  the language prints what came before and faults. That isn't the
  beginning of what perl prints (D12). Stevan's answer (2026-11-25):
  a perl that runs out of memory as it compiles is outside the
  promise. The other option was a constant folder in the compiler.
- **The compiler was held to the reviewer's model and to perl**
  (`briefs/step3-review/compiler.py`): 106,000 random statements over
  the whole grammar, half of them with newlines and comments for
  blanks. The model prints for 55,002 of them; the compiler prints
  what perl prints for 54,969 and refuses 33, each for one of two
  rules where it is stricter than the model (brackets round the left
  of `x` in `say`'s argument; a sign on the line below a named unary
  operator). Of the statements the model faults on or refuses, 1,800
  were tried one to a program. Nothing WRONG.
- `make test` takes about two minutes now, most of it perl run eight
  times over each test by the oracle. No test asks perl for a long
  string: the first draft of two did (2 GB, as perl compiled them,
  eight times each), and the machine killed processes for it.
- An identifier past ASCII (SURFACE had it at this step) waits for
  step 5, where names begin.

**Proposed 2026-11-24, and agreed the same day: Stevan took the
recommendation on each of the seven questions below, which are now
D39 (Q1), D40 (Q2), D41 (Q3), D42 (Q4), D43 (Q5), D44 (Q6) and D45
(Q7, which amends step 2's D35).** The text is kept as it was
proposed, since it is the reasoning. Everything here
about perl was run under 5.42.0:
[`briefs/step3-strings-as-numbers.py`](briefs/step3-strings-as-numbers.py)
(strings and numbers under every past perl can give them: 41,594
operations) and `briefs/claims.py`. Traps: T34, T38, T45, T47, T57,
T69, T73, T78, and T83 to T93, found writing this and by the review
of step 2.

#### The picture

A third kind of value, the **Str**: a sequence of Unicode characters,
immutable (D24). This step brings the literals, `.` and `x`, seven
builtins, `print`, and the two crossings between strings and numbers.

```
   "12" + 1        a Str where a number is wanted  --->  Int or Num     (Q2)
   "n = " . 0.3    a number where a string is wanted --->  Str          (settled: what say prints)
```

A number as a string is settled: what `say` prints (D36's fault
included). **A string as a number is the hard half**, and D23 saw
only part of it. perl decides what a string is worth the first time
it is used as a number, and keeps the answer in the value; and it
decides differently for a first use that wants an integer and one
that wants a float. So one string can have two numeric values:

```
my $s = "3.0";                            my $s = "3.0";
                                          my $t = $s > 0.5;
say $s + 9007199254740990;                say $s + 9007199254740990;
# 9.00719925474099e+15                    # 9007199254740993
```

`step3-strings-as-numbers.py` asks perl for every answer it can give
(each operand fresh, after a float use, after an integer use): for
9,596 of 41,594 operations there is more than one. A value in the
language has no past, so the rule has to give perl's answer where
every past agrees and fault where they differ (Q2). The review of
step 2 found the same thing in plain numbers, where step 2's own
search had missed it (Q7).

#### The language at step 3

- **Literals.** `'...'` with `\\` and `\'`. `"..."` with the escapes
  of Q5, and no interpolation: an unescaped `$` or `@` is refused
  until step 16 (T34). A string may run over lines.
- **`.`** joins two values as strings, at the level of `+` and `-`.
  **`x`** repeats a string, at the level of `*`: `"ab" x 3`.
- **Builtins**: `length`, `uc`, `lc`, `ord`, `chr`, `substr` (reading,
  two or three arguments), `index` (two or three). Q3.
- **`print`**, as `say` without the newline: one argument, a statement.
- **`use utf8;`** for a source with characters past ASCII, on a line
  before the first of them (T73); **`use open`**, Q1.
- A Str where a number is wanted, and a number where a string is.

Left for later steps, and refused until then: interpolation, `q`,
`qq`, heredocs, `sprintf`, `join`, `reverse`, `ucfirst`, `lcfirst`,
`rindex`, four-argument `substr` (16); `eq` and the comparisons (4);
lists, so `say "a", "b";` (9, 10); case mapping past ASCII (T45).

#### The questions

**Q1. Text past ASCII on standard output.** D24 says the streams are
UTF-8, and the oracle runs perl with `-CSDA` to make perl agree. But
the file alone doesn't say so: plain `perl FILE` prints `é` as the
one byte E9, and `☺` as UTF-8 with a `Wide character` warning.
(a) As it is: nothing in the file, and D2 carries a footnote, "with
perl's streams as UTF-8".
(b) **Recommended: the file says it, and only when it needs to.**
`use open ':std', ':encoding(UTF-8)';` joins the closed list of
pragmas (D16), after `use v5.42;` and beside `use utf8;`. With it,
plain perl prints UTF-8, and so does the language. Without it,
printing a character past ASCII is a fault, since perl would print
something else (one byte) or warn. A program that prints only ASCII
needs nothing. The oracle then runs plain `perl FILE`, with no
switches, which is D2 as written; D10's `-CSDA` goes. It is also what
your own style guide asks for.
(c) Require the line in every program: no fault to explain, and
three lines of preamble on `say 42;`.

**Q2. Which strings are numbers, and what of the two answers.** In
silence perl takes: digits; digits with a point; an exponent; a sign;
blanks before and after (so `"12\n"`, a line just read, is 12). It
warns on anything else (`""`, `"abc"`, `"12abc"`, `"0x10"`,
`"1_000"`), so those fault (D15). It also takes `"Inf"`, `"NaN"` and
`"0 but true"` in silence: D37 makes the first two faults, and I
propose the third is one too. Then, by how the string is written:

| The string | perl, by the string's past | Proposed |
|---|---|---|
| Digits: `"12"`, `" -12 "`, `"012"` (which is 12) | always the integer | The Int; a fault past the Ints |
| An exponent, whole, below 2^53: `"1e3"`, `"1.5e1"` | always the integer | The Int |
| An exponent, whole, 2^53 or more: `"1e16"` | the integer, or the float: `"1e16" + 1` is `10000000000000001` or `1e+16` | A fault (D23 has this) |
| A point or exponent, not whole: `"1.5"`, `".5"`, `"1e-3"` | always the float | The Num |
| A point, no exponent, whole, below 2^53: `"3.0"`, `"5."`, `"0.0"` | the float, or the integer once it has been used as a float | See below |
| A point, whole, 2^53 or more: `"10000000000000000.0"` | always the float | The Num |

The fifth row is the new one. `"3.0" + 1` is 4 either way, and the
two answers differ only when something is too large for a double to
hold exactly, as in the example above.
(a) **Recommended: such a string is the Num, arithmetic with it is
float arithmetic (perl's answer for a string with no past), and it
faults when whole-number arithmetic would have given another answer**:
when the other operand, or the exact answer, is 2^53 or more. So
`"3.0" + 1` is 4, `"10.00" * 3` is 30, and the example above faults.
The model has this rule and never gives a value perl doesn't, under
any past, on the 41,594 operations.
(b) A string with a point or an exponent that is whole is not a
number at all: `"3.0" + 1` faults. One sentence, and a price list
read from a file stops at `"10.00"`.

A minus sign before a string has the same trouble, and one more:
perl negates `"+0"` as text, into the string `-0`. Proposed: the
string must be a number, the answer is a Num, and a whole number of
2^53 or more, or a string that starts with `+`, is a fault. T47's
`-"foo"` (which perl makes `-foo`) is a fault as not a number.

**Q3. The builtins, and how they are called.** `length`, `uc`, `lc`,
`ord` and `chr` take one argument, and are written as perl's named
unary operators are, with brackets or without: `length $s` in time,
`length "abc"` now. Without brackets the argument runs over
arithmetic and `.` and stops before a comparison, which is perl's
rule and has a trap in it that falls out loudly: `length "abc" + 1`
is `length("abc" + 1)`, a fault. `substr` and `index` take two or
three arguments, and **I propose brackets are required on them**:
perl allows `substr $s, 0, 1`, and it is the list-operator parsing
D21 is wary of, for a spelling nobody uses. (`ord` and `chr` aren't
in the outline; D24 needs some way to make a character and to look
at one.) What they do at the edges is perl's, enumerated by the
model: `substr("abcdef", -9, 3)` is empty in silence, and
`substr("abcdef", 7)` warns, so that one faults (`substr outside of
string`). `uc` and `lc` fault on a character past ASCII until a step
brings perl's tables (T45).

**Q4. Which characters a string may hold.** perl's strings hold any
number as a "character": surrogates, numbers past U+10FFFF, anything
below 2^63. It builds them in silence and warns when one is printed.
(a) **Recommended: a character is a Unicode scalar value** (0 to
U+10FFFF, less the surrogates). `chr` of anything else is a fault,
and such an escape in a literal is refused. The 66 noncharacters
(U+FFFE and its kin) are characters, and printing one is a fault,
because perl warns there (D15).
(b) As perl: anything in a string, and the fault only at printing.

**Q5. Escapes in double quotes.** In, as perl has them: `\n \t \r \f
\b \a \e \0`; `\\ \" \$ \@`; `\x41`, `\x{263A}`; octal `\101`
and `\o{101}`; `\N{U+263A}`. A backslash before any other
punctuation mark is that mark (perl says nothing). Refused: a
backslash before any other letter or digit (`\q`, `\8`: perl warns);
`\x` with no digits after it, and `\x{}` (perl gives a NUL, in
silence: T86); `\c`; `\N{name}`, which needs the names of every
character; and `\U \L \u \l \Q \E \F`, which belong with
interpolation (step 16).

**Q6. Small cuts, and the faults' names.**
- `x` is a word on its own: `"ab" x 3`. `"ab"x3` and `"ab" x3` work
  in perl and are refused (T57). Its count is cut to a whole number;
  a negative one is a fault (perl warns), as is a string that isn't a
  number.
- A dot after a blank is concatenation, as in perl: `1 .5` is `15`
  (T90). Hard against a number it stays refused (D38).
- New faults: `not a numeric string`; `two answers in perl` for Q2's
  cases (the wording to be settled with the code); `substr outside of
  string`; `negative repeat count`; `not a character` (Q4); `a
  character past ASCII printed without use open` (Q1); `uc` and `lc`
  past ASCII.

**Q7. A hole in D35, found by the review of step 2.** D35 says two
integral operands are added, subtracted and multiplied as whole
numbers. perl has a shortcut in front of that rule: when both
operands carry a float, it works in floats; and an Int that has been
used as a float carries one from then on, if a double holds it
exactly.

```
my $x = 10000000000000000;                my $x = 10000000000000000;
                                          my $t = $x / 3;
say $x + 1.0;                             say $x + 1.0;
# 10000000000000001                       # 1e+16
```

Without variables nothing has a past, so nothing built is wrong: `say
10000000000000000 + 1.0;` prints `10000000000000001` in perl and
here. From step 5 it would be. The two answers always differ in what
they print, so the only sound rule is a fault.
(a) **Recommended: in `+`, `-` and `*`, a whole number of 2^53 or
more that a double holds exactly (10^16, 2^60, a nanosecond clock)
faults when the other operand is integral and not an Int**: a whole
Num, or a string. With another Int, perl works on integers whatever
came before, and nothing changes; with a Num that isn't whole it
works on floats whatever came before. Two Ints are the common case
and are untouched. The model has this, and holds under every past.
(b) Leave D35 as it is until step 5, and decide there. The rule would
then change under programs already written against it.

#### The build, once the questions are answered

- **`t/models/str.py` first, red before any code.** Python's `str` is
  D24's string, code point for code point. The model writes: every
  operator over strings and numbers at the edges of Q2; `substr` and
  `index` over every position from well before to well past each of a
  few strings; `x`, `.`, `length`, `ord`, `chr`, `uc`, `lc`; and a
  fault test for each fault. perl confirms each line.
  `briefs/step3-strings-as-numbers.py` is its starting point.
- **An adversarial review of this proposal** before the build, and of
  the claim behind Q2 (that a string's past shows nowhere the rule
  doesn't fault).
- **The lexer learns where it is**: after a value, a dot is an
  operator and `x` is one; before one, a dot begins `.5` (D29 said
  the parser would tell it). **Strings on the heap**, allocated and
  never freed until step 7 brings the collector. **The oracle** loses
  `-CSDA` if Q1 is (b).
- Leave out: everything listed above as later.

### 4. Booleans, undef, comparison, logic (done)

Referee: perl. Size: large.

**Built 2026-11-25**, by Fable 5.2, as agreed below, and with these
differences and findings:

- **The model and perl agree on every line**: `t/models/bool.py`
  writes 300 to 307, about 13,000 lines (every comparison over the
  edges of D35 and D40, truth of every kind of value, what each
  logical operator gives, a boolean wherever a number or a string is
  wanted, what is not worked out) and 40 programs that fault once
  each, an undef in every place that wants a value among them. perl
  5.42 printed the model's answer for each.
- **The model was not written first this time.** The compiler was,
  and the model the same hour, from the definition and not from the
  compiler; it found nothing in the runtime. The order matters less
  than that the two are separate derivations, but the plan said
  model first, and step 5 should do it that way.
- **One refusal more than the proposal had** (T109, D51): in a list
  of arguments a word operator takes the list. `substr("abcdef", not
  0, 1)` is `abcdef` in perl, in silence, `not` having taken `0, 1`.
  So `not`, `and`, `or` and `xor` are in brackets of their own there.
- **T101's refusal follows the list down** (T104): through the right
  of `||`, `&&`, `//`, `or`, `and` and both branches of `? :`.
- **The generated C has its first branches**: an operand that may not
  be worked out is an `if` round its statements, with the value in a
  temporary declared before it. Breaking that on purpose, both ways,
  fails tests 305, 307 and 362.
- **The runtime was broken 50 ways on purpose**
  (`briefs/step4-mutations.py`): 49 caught the first time, and the
  other changes nothing a program can see (a whole Num is below 2^53,
  so beside it an Int's double is on the same side as the Int).
- 364 and 360 to 363 are by hand with perl's answers: how the new
  rows group, each line chosen so that a wrong grouping prints
  something else; 380 to 407 are the refusals.
- **The adversarial review of the definition** ran beside the build:
  1.26 million random statements over the whole grammar, 950,000
  comparisons, and a search of pasts by a method of its own (every
  state perl can put a variable in, found breadth-first through 134
  kinds of use, then every look in every state: 18 million looks; and
  207,000 whole programs). **The claim that no comparison, test of
  truth or boolean turns on a past the language doesn't fault was not
  refuted**, the first of three such claims to stand. Two findings.
  One the build had met (T109). The other is new in perl 5.42: it
  warns of a precedence problem when an unbracketed `!` is the left
  operand of a comparison, `!$x == $y` (T115). Refused now, test 407;
  D50 carries it.
- **The compiler was held to the reviewer's model and to perl**
  (`briefs/step4-review/compiler.py`), as step 3's was: 83,000
  random statements, of which the model prints for 37,103. The
  compiler prints what perl prints for 36,866 and refuses 236, by
  rules where it is the stricter (a bare `not` as a last argument,
  `!` before `<=>`). The one left over is D46's case: a constant
  perl can't build, in an operand that is never worked out.

**Proposed 2026-11-25, and agreed the same day: Stevan took the
recommendation on each question below, which are now D47 (Q1), D48
(Q2), D49 (Q3, and what had nothing to choose), D50 (Q4) and D51
(Q5).** The text is kept as it was proposed. Everything here about perl was run under
5.42.0: [`briefs/step4-comparisons.py`](briefs/step4-comparisons.py)
(every comparison, test of truth and boolean in arithmetic, under
every past of each operand) and `briefs/claims.py`. Traps: T33, T39,
T51, and T104 to T108, found writing this.

#### The picture

Two more kinds of value, and the operators that ask questions.

```
            as a number      as a string       true?
 undef      a fault          a fault           no
 false      0                ""                no
 true       1                "1"               yes
 Int, Num   itself           as say prints     unless it is zero
 Str        by D40           itself            unless it is "" or "0"
```

A comparison gives a **boolean**: `true` or `false`, which are also
words a program may write. **undef** is the one value that is no
value: asking whether something is defined, or true, is all that may
be done with it. Then the ladder, perlop's, tightest first; this step
adds what is in capitals:

```
 **
 NOT-SIGN !, and the signs - +
 * / % x
 + - .
 length uc lc ord chr DEFINED            (the named unary operators)
 < > <= >= LT GT LE GE
 == != <=> EQ NE CMP
 &&
 || //
 ? :
 NOT
 AND
 OR XOR
```

**What I expected to be the hard part wasn't.** Steps 2 and 3 each
claimed that a value's past shows nowhere their rule doesn't fault,
and each had that refuted by a review. So before writing this I asked
perl first: 57,376 numeric comparisons, each under 25 pairs of pasts
(fresh, used as a float, as an integer, as a string, as both), 12,412
string comparisons and tests of truth, and 2,400 uses of a boolean in
arithmetic. perl has more than one answer for 8,609 of the
comparisons, every one of them a string D40 already faults on. The
rule is D35's one question again and needs no new fault. (The reason
is in perl's source: it marks a number as carrying a float only when
the float is exactly the number, so two whole numbers past 2^53 that
differ are never compared as the one double they share.) The review
will try to refute it with more pasts than my five.

What is hard is how perl reads the words, which is where Q2, Q4 and
Q5 come from.

#### The language at step 4

- **`true` and `false`**, bare; and the results of the comparisons,
  of `!`, `not`, `xor` and `defined`. Q1.
- **`undef`**, bare, and **`defined`**, a named unary operator like
  `length`. Q2.
- **`== != < <= > >=`** and **`<=>`**: both operands as numbers
  (D40: a string that isn't a number faults). Both integral, the
  whole numbers compared exactly; otherwise the doubles compared, so
  `9007199254740993 == 2 ** 53` is true, as in perl (T39). `<=>` is
  the Int -1, 0 or 1.
- **`eq ne lt le gt ge`** and **`cmp`**: both operands as strings, a
  number being what `say` prints for it (so `10 lt 9` is true, `0.1 +
  0.2 eq 0.3` is true where `==` is false, and D36's fault applies),
  compared character by character. No locale.
- **Truth is perl's**: false is undef, `false`, a number that is
  zero, the empty string, and the string `"0"`. `"0.0"`, `"00"` and
  `" "` are true.
- **`!`**, at the level of the signs, gives a boolean. **`&&`, `||`
  and `//`** give one of their operands, not a boolean: `2 || 3` is
  2, `0 && 1` is 0, and `//` asks defined, not true. The right
  operand is not worked out unless it is needed, so `1 || 1 / 0` is
  1, and a fault there doesn't happen. **`? :`**, grouping from the
  right, works out one branch.
- **`not`, `and`, `or`, `xor`**: `not` and `xor` give booleans, `and`
  and `or` an operand. Q5.
- Faults: `undef where a number is wanted`, `undef where a string is
  wanted` (which is what `say undef` is).

Left for later, and refused: `^^` (new in 5.40), `~~`, the bit
operators and shifts, `<` `>` chains (Q4), `unless`-style words,
assignment.

#### The questions

**Q1. What a boolean is, when it isn't being tested.** perl prints
`true` as `1` and `false` as an empty string, adds them as 1 and 0,
and says nothing: `say 1 == 2;` prints an empty line, `true + 1` is
2, `false . "x"` is `x`. And false is not the empty string: `"" == 0`
warns and `false == 0` doesn't.
(a) **Recommended: as perl.** A boolean is a kind of its own; as a
number it is the Int 1 or 0, as a string `"1"` or `""`, in silence.
D15 already says what perl does silently stays, and `$count += $x >
3` is ordinary Perl. The script holds "the Int 1 or 0" to perl beside
every other operand under every past.
(b) A boolean is only for testing: as a number or a string it faults,
printing included. Stricter than perl in the way a typed language
would be, and `say $a == $b` stops.

**Q2. Where `undef` may stand.** To perl `undef` is an operator that
takes an argument, the thing to make undefined, and it takes what
follows for one whenever it can (T105): `undef * 2` is undef of a
glob called `2`, in silence; `undef + 1`, `undef < 1` and `undef x
3` don't compile; `undef == 1` and `undef // 1` are read as written.
(a) **Recommended: bare `undef` may be followed by `)`, `,`, `;`,
`?`, `:` or a logical operator (`//`, `||`, `&&`, `and`, `or`,
`xor`), and by nothing else.** That is every place it is useful.
Before any other operator it is refused, with a message that says to
write `(undef)`; and there it faults when the program runs, since
undef is no number and no string (D15). `undef(...)` with an
argument is the operator on a variable, already cut.
(b) Always in brackets, `(undef)`, wherever it is an operand: one
rule, and `$x // undef` needs brackets it doesn't need in perl.
With either: **`length(undef)` is undef**, in silence, as perl has
it, and `defined`, `//`, `!` and the tests of truth take an undef;
everything else that wants a number or a string of it faults.

**Q3. Nothing to choose, but worth your eye: `&&` and `||` give an
operand.** `say 0 || "x";` prints `x` and `say 5 && 7;` prints 7. It
is what makes `$x || "default"` work, and it means these two are not
"boolean operators" in the language's types later (step 25). The
alternative, booleans only, isn't Perl.

**Q4. Chains.** Since 5.32 perl chains comparisons of one row: `1 < 5
< 3` is `1 < 5 && 5 < 3`, false; `1 != 1 == 0` is `(1 != 1) && (1 ==
0)`, false, where reading from the left gives true (T108). `<=>` and
`cmp` don't chain and don't compile in one.
(a) **Recommended: refuse two operators of one row with no brackets
between them**, as `SURFACE.md` already has it (Later). `1 < 2 == 1`
is fine, being two rows. Nothing is lost that brackets or `&&` don't
say.
(b) Chain as perl does. It is in the language of the day, `0 <= $i <
$n` reads well, and it costs the rule that the middle operand is
worked out once. A later step can take it without breaking a program
that (a) accepts.

**Q5. `not`, `and`, `or`, `xor`.** Two traps.
The first has one answer. These bind more loosely than `say` does:
`say 0 or 2;` is `(say 0) or 2`, prints `0`, and perl warns; `say
true and false;` prints `1` and perl says nothing at all (T106). So
**a word operator after `say`'s argument is refused**, and inside
brackets, `say(0 or 2)`, it is the argument's. `... or die` comes
with `die` (step 15).
The second is a choice. `not 0 || 1` is `not (0 || 1)`, false. But
`not(0) || 1`, and `not (0) || 1`, are `(not 0) || 1`, which is 1: a
bracket after `not` is all it takes, as after `length` (T107).
(a) **Recommended: refuse an operator that binds tighter than `not`
after `not (...)`.** `not ($a == $b)` is fine; `not ($a) || $b` is
refused, with a message that says which brackets to add. It is T25's
rule for `say (...)`, for the same reason: the two readings differ in
silence.
(b) As perl, which is also what D41 does for `length ("ab") . "c"`.
Consistent, and a known trap kept.

#### The build, once the questions are answered

- **`t/models/bool.py` first, red before any code.** The comparisons
  over the Ints, Nums and strings at the edges of D35 and D40 (it
  imports `str.py` and `num.py`); truth of every kind of value; what
  each operator gives, operand or boolean; a boolean wherever a
  number or a string is wanted; and a fault test for each fault at
  its edge, an undef in each place that wants a value.
- **An adversarial review of this proposal**, started with it: the
  definition against perl, and the claim that no comparison turns on
  a past the rule doesn't fault.
- **By hand, with perl's answers**: precedence and grouping, each
  line chosen so that two readings print differently; what each
  operator leaves unevaluated, by a fault that doesn't happen;
  spellings (`1<2`, `"a"lt"b"`, `1?2:3`); each refusal.
- **Lexer**: `true`, `false` and `undef` end a value, so an operator
  comes next; the word operators after a value. **Parser**: the
  rows, `? :`, the rule for one row; what may follow `undef`. **The
  checker**: T101's list context goes down through the right of `||`,
  `&&`, `//`, `or`, `and` and both branches of `? :` (T104).
  **Generated C**: the first branches. An operand that may not be
  worked out is a block of its own, entered or not: `if` and a
  temporary, no `goto`. **Runtime**: two tags, undef and boolean;
  `rt_truth`; the comparisons; every operator's fault for an undef.
- Leave out: variables, so `defined $x` and `$x // 1` wait for step
  5; `if` and the other statements (5, 6); `^^`; chains unless Q4 is
  (b).

### 5. Lexical scalars, assignment, blocks, `if` (done)

Referee: perl. Size: large.

**Built 2026-11-25**, by Fable 5.2 (the size the line asks for), as
agreed below, and with these differences and findings:

- **The model was written first, and was red before there was any
  code** (`t/models/var.py`, commit 529a134). It is the first model
  of statements: a program is a list of them run against scopes of
  places, and an expression gives a place or a value, so that a late
  read is the model's own and not the compiler's. It writes 500 to
  504, about 5,000 lines on which perl 5.42 agrees with it (every
  `++` and `--` over D52's table, fresh and after the variable has
  been used each way; every assigning operator over step 3's and 4's
  values; each shape of late read; scopes; `if` chains with each arm
  taken and not), and 29 programs that fault once each, 520 to 546
  and 550, 551.
- **Holding the model to perl found two things before the compiler
  existed.** A row of dots is one operation to perl, which reads
  every piece of it late: `$x . "a" . ($x = 5)` is `5a5` (T117). And
  an empty bare block is an anonymous hash (T116). The second is
  refused. The first is **D57**: a concatenation in
  which a later piece changes a variable an earlier piece reads is
  refused. It was not in what Stevan agreed, and he took it when he
  saw it, the same day. T110's row had `$x . ""` down as a value,
  which it isn't beside another dot.
- **The compiler went green on the model's 32 tests the first time
  it ran**, which is what a model written first is for; what was
  wrong was found by asking perl about what the model doesn't write.
  `if (!($x = 5))`, `if (not $x = 5)` and `if (+($x = 5))` warn in
  perl and were accepted: D53's rule now goes through `!`, `not` and
  a unary plus (T112's row said perl was quiet under `!`; it is, in
  `say(!($x = 5))`, and not in a condition). `$x = undef if $y;` was
  refused and is plain perl. A fault in the test of a modifier that
  spans lines named the line of the `if`, where perl names the line
  the statement starts on (T118). After `$x++` the lexer expected a
  value, so `$x++ or ...` and `$x++ x 3` didn't parse.
- **A statement is one assignment**: `$x = 1 and $y = 2;` is refused
  (D56 says what a statement is; perl also warns of this one, `Found
  = in conditional`).
- **A new pass**, `resolver.ts`, as D29 drew it: each variable to its
  `my`, by number, before any C is made. It runs before the checker.
- **The generated C**: a variable is a C local in the C block of its
  scope, never copied into a temporary, so it is read when the
  runtime call that uses it is made (D14). Where an operator gives
  one of two operands (`||`, `? :`) the C keeps a pointer to it, and
  a statement's temporaries are all declared at its top so that a
  pointer set in a branch is good after it.
- **The runtime and the code generator were broken 74 ways on
  purpose** (`briefs/step5-mutations.py`: 37 in `rt.c`, 37 in the
  compiler, the second kind new with this step). 71 were caught the
  first time. One was a hole: a string that is exactly 2^53, stepped
  back under it, had no test at its edge (550 and 551 now). One was
  a check that could never matter, and is gone from the runtime
  (every double of 2^53 and up is whole). And one no program of this
  step can see: a `my` that isn't made undef again when its block is
  entered a second time. **Step 6 must test that**, with its first
  loop.
- 560 to 565 are by hand with perl's answers (how `++`, `--` and
  assignment group; the shapes after `say $x` that are not a file
  handle; scopes; `if`; the assigning operators; the concatenations
  D57 lets through); 547 to 549 are faults whose line is the point;
  570 to 613 are the 44 refusals, each with what perl does in its
  comment, run to write it.
- **The adversarial review** (`briefs/step5-review/`) ran beside the
  build and then on the compiler: 698,000 programs against a model
  of its own before there was a compiler, 57,000 through the
  compiler afterwards, and texts cut into tokens and joined again
  with blanks and comments at random. It found the three things the
  build had found (D57, the empty block, `!` over a tested `=`), on
  its own, and **seven kinds of program the compiler took that it
  should not have** (T125 to T130, and more of T112):
  - **One printed what perl doesn't.** `$t .= ($u = $x . $z);` never
    assigns `$u` in perl 5.42 or 5.38: a fault in perl's own joining
    of dots (T129). Refused, under D57.
  - **`++` and `--` on a float of 2^53 or more** faulted only when
    one more was the same float, and perl warns by where the float
    is: 2^53 + 2 and one more is a tie that rounds away (T130). The
    builder's evidence script had no such value; it has them now,
    went red, and the rule in it, the model and the runtime is
    perl's own line. Tests 523 and 552 to 554, each edge broken on
    purpose and caught.
  - **Five where perl warns or doesn't compile**: a tested `=` whose
    right side perl folds to a constant, `$x = 0 && $y`; a variable
    taken for a file handle after `substr(` and `index(` (T125); a
    name of more than 251 characters (T126); `$x =- $y` (T127); and
    `say ("a")` with its `if` on the next line (T128).
  All seven are refused or faulted now, tests 566 and 614 to 624.
- **The claim stood**: that a variable's past shows nowhere the
  language doesn't fault. 10,000 pairs of programs, one with reads
  put in that give its variables a past: perl's two outputs parted
  in 325, and in every one the model had faulted by then. 223,000
  single programs of pasts broke nothing but T130. That is the
  second such claim of five to stand, and the first with variables.
- **The compiler and the reviewer's model never disagreed**: wherever
  the compiler printed, the model printed the same. Of 57,000
  programs the compiler agreed with perl on 32,060, faulted on
  3,886, refused 5,810, and was wrong on 145, all of the seven
  kinds; 15,099 that the model faults on were sampled, not run.
- **Not checked by the review**: characters past ASCII; programs of
  more than about forty statements; the line a fault names; clang.
  The builder's tests cover the third (547 to 549) and the fourth.

**Proposed 2026-11-25, and agreed the same day: Stevan took the
recommendation on each question below, which are now D52 (Q1), D53
(Q2), D54 (Q3), D55 (Q4) and D56 (Q5, what had nothing to choose).**
The text is kept as it was proposed. Everything here about perl was run under
5.42.0: [`briefs/step5-increments.py`](briefs/step5-increments.py)
(`++`, `--` and the assigning operators under every past of the
variable) and `briefs/claims.py`. Traps: T1, T26, T30, T43, T44, T58,
T93, and T110 to T114, found writing this.

#### The picture

Until now a program was a list of things to print, each worked out
from literals. This step gives it **places to keep a value**, and
**statements that choose**.

```
 my $x = 5;              a place, in the block it is declared in
 $x = $x + 1;  $x += 1;  $x++;      putting a value in a place
 { ... }                 a block: a scope for the places declared in it
 if (...) { ... } elsif (...) { ... } else { ... }
 say $x if $x > 3;       one statement, on a condition
```

Three things are new for the compiler, and they are the step.

**A resolver.** Every `$x` is tied to its `my` before any code is
made: use before `my`, a second `my` in one scope, and `my $x = $x`
with no outer `$x` are refused, as perl refuses or warns of each.

**A value now has a past, in perl.** Every rule of steps 2 to 4 was
written so that a value needs none: it faults where perl's answer
turns on what a value was used as before. With no variables that was
a promise about the future; from here a program can use `$x` as a
float on one line and as an integer on the next. Those rules were
each tested that way (their evidence scripts are programs with
variables), so nothing changes, but this is the step where they are
load-bearing, and the review is asked to break them again. What this
step adds to the question is `++` and `--`, which change a variable
where it stands by routes of their own (Q1).

**An operand that is a variable is read when its operator runs** (D14,
decided). `my $x = 3; say $x + ($x = 5);` prints 10. The generated C
already has the shape for it: a variable is a C local and is never
copied into a temporary. What is new is how far "is a variable"
reaches (Q5).

#### The language at step 5

- **`my $x;`** and **`my $x = EXPR;`**: one variable, undef until it
  is given a value, visible from the next statement to the end of its
  block. A name is a letter or `_`, then letters, digits and `_` (Q4).
- **`$x = EXPR`**, and **`+= -= *= /= %= **= .= x= ||= &&= //=`**:
  `$x OP= E` is `$x = $x OP E` (held to perl on 7,524 operations
  under every past), with `||=`, `&&=` and `//=` working `E` out only
  if it is wanted.
- **`++$x`, `$x++`, `--$x`, `$x--`** (Q1).
- **Blocks** `{ ... }`; **`if`**, **`elsif`**, **`else`**,
  **`unless`** (Q3); **`STATEMENT if COND;`** and **`unless`**.
- A statement is `say`, `print`, a `my`, an assignment, a `++` or
  `--`, a block, or an `if`. An expression that only has a value,
  `$x + 1;`, is refused: perl warns that it is useless.

Left for later, and refused: `my ($a, $b)` and every list (9);
`our`, `local`, `state`; loops (6); `do BLOCK`; a `my` in the right
operand of `&&`, `||`, `//` or a branch of `? :`, or under a
modifier (D21, T30); the special variables.

#### The questions

**Q1. `++` and `--`.** perl has five routes through each, by what
the variable holds and what it has been used as. The rule, held to
perl on 456 cases under seven pasts each:

| The variable holds | `++` | `--` |
|---|---|---|
| undef | 1 (and `$x++` is worth 0) | -1 (and `$x--` is worth undef: T43) |
| true, false | the Int one more | the Int one less |
| an Int | the Int one more, or `integer overflow` | one less, or `integer overflow` |
| a Num | what `$x + 1` is (D35): the Int if the Num is whole and below 2^53, otherwise the Num | the Num one less, always; a fault if the Num is whole and the answer reaches 2^53 in size (T93) |
| a Num so large that the step is lost (`1e16`) | a fault: perl warns | a fault: perl warns |
| a string that is a number | the Num one more or less, whatever kind of number it is; a fault if it is whole and reaches 2^53, and for `++` if it is digits that begin with a zero | |
| any other string | a fault (T44) | a fault |

Three rows need a word. **`--` on a Num is not `$x - 1`**: perl
subtracts as a float unless the Num has been used as an integer, so
the answer is a Num where `$x - 1` is an Int, and at 2^53 the two
part. **A string stepped is a Num**, because perl steps a fresh
string of digits as text (`"12"` becomes the string `"13"`, `"009"`
becomes `"010"`) and one that has been used as a number as an
integer, 10. The Num prints as both do, and faults where they
differ. (My first run of the evidence missed the `"009"` case: it
compared the numbers and not what printed. It compares both now.)
**perl's string increment** (`"aa"` to `"ab"`, `"Az"` to `"Ba"`,
`"zz"` to `"aaa"`) is cut, as `SURFACE.md` has had it, and so is the
silent -1 that `--` makes of `"ab"`.
(a) **Recommended: the table.**
(b) `++` and `--` on an Int, a Num or an undef only, and a fault on a
string or a boolean. Two rows fewer, and `"12"` stops being a number
in this one place.

**Q2. An assignment as a condition.** `if ($x = 5)` is nearly always
a slip for `==`, and perl warns `Found = in conditional` when the
right side is a constant, after it has folded what it can: `if ($x =
2 + 3)`, `($x = 6) && ...`, `if (my $y = 6)`, `if (1 && ($x = 6))`.
It says nothing of `if ($x = $y)` or `if ($x += 1)` (T112).
(a) **Recommended: refuse a `=` whose right side has no variable in
it, wherever its value is tested for truth** (an `if` or `unless`, a
modifier, the test of `? :`, the left of `&&`, `||`, `//`, `and`,
`or`, and what those pass a test down to). That is every case perl
warns of and a few it doesn't, with no constant folder; and `if ((my
$n = next_one()) > 0)` and, later, `if (my $m = f())` stay.
(b) Refuse every `=` as a condition. Simpler to say, and the idiom
`if (my $m = f())` is lost for good.

**Q3. `unless` with `else`.** perl allows `unless (...) { } else { }`
and `unless (...) { } elsif (...) { }`.
(a) **Recommended: `unless` alone, and as a modifier.** With an
`else` it is an `if` written backwards, and most style guides say
so.
(b) As perl.

**Q4. Names.** `SURFACE.md` has "an identifier past ASCII, with `use
utf8`" as In at this step. perl's rule for which characters make a
name is Unicode's, with its own exceptions.
(a) **Recommended: names are ASCII for now** (Later, not Cut). A
character past ASCII stays refused outside strings and comments.
(b) Unicode names now, as perl has them, which is a table and its
edges.
With either, **`$a` and `$b` are refused as names**: perl allows `my
$a`, and then `sort { $a <=> $b }` in the same scope is broken. Say
if you would rather meet that at step 10.

**Q5. Nothing to choose, but worth your eye.**
- **How far "the variable itself" reaches** (T110). `$x`, `($x)`,
  `+$x`, `$x = E`, `$x += E`, `++$x`, and whichever operand `||`,
  `&&`, `//` and `? :` give, are the variable, read late: `($x || 0)
  + ($x = 5)` is 10. `$x++`, `-$x`, `$x . ""` are values: 8, 2. The
  language agrees, as D14 has it; the generated C keeps a pointer
  where it used to keep a copy.
- **What an assignment may be assigned to**: a variable. perl takes
  `($x = 5) = 7`, `($x += 1) *= 3` and `(1 ? $x : $y) = 8`; D17
  already has values flowing and not places, and these are refused.
- **`say $x -1;` dies** (T26, T111): perl takes `$x` for a file
  handle when a variable comes first after `say` or `print` and what
  follows the blank after it could begin a value: `-1`, `+$y`, `.5`,
  `++`, `<name`. `say($x -1)` dies the same way. `say $x - 1;` and
  `say $x-1;` are fine. Refused, by perl's own list of what it looks
  for, read from its source.
- **Which statements are refused**: one that only has a value (perl
  warns); `my` under a modifier, `my $x = 10 if $c;`, which is
  silent and leaves the last call's value behind (T30).

#### The build, once the questions are answered

- **`t/models/var.py` first, red before any code** (step 4 didn't,
  and the plan said it should). The model has an environment, and
  writes programs of several statements: every `++` and `--` over
  the edges of Q1's table, before and after the variable is used
  each way; every assigning operator over step 3's and 4's values,
  an undef on the left included; late reads, each shape of T110;
  scopes and shadowing; each branch of an `if` chain taken and not.
  And a fault test for each fault at its edge.
- **An adversarial review of this proposal**, started with it: the
  definition against perl, and the claim that a variable's past
  shows nowhere the language doesn't fault, now that a program can
  give it one. The last three reviews each refuted a claim of that
  kind.
- **Lexer**: `$name`; `++` and `--`; the assigning operators; `{`
  `}`; perl's file-handle guess after `say` (T111). **Parser**:
  statements in blocks; `if` chains and modifiers; assignment, right
  to left; `my`. **Resolver** (new): scopes, each name to its
  declaration, the three refusals. **Checker**: Q2's rule; what a
  statement may be; D21's places for `my`. **Generated C**: a
  variable is a C local in a C block; a value that is one of two
  operands (`||`, `? :`) is a pointer to it; temporaries are declared
  at the top of their statement so that a pointer to one outlives
  the branch that set it. **Runtime**: `rt_inc`, `rt_dec`; the
  assigning operators are the operators.
- Leave out: everything listed above as later.

### 6. Loops (done)

Referee: perl. Size: medium.

**Built 2026-11-25**, by Fable 5.2 (a size above what the line asks
for), as agreed below, and with these differences and findings:

- **The model first, red before any code** (`t/models/loop.py`,
  commit 394c2ab), on step 5's: a `last` or a `next` is a Python
  exception that the loop it is for catches. It writes 700 to 703,
  about 3,900 lines on which perl 5.42 agrees with it (each kind of
  loop run no times, once and many; `last` and `next` from a loop in
  a loop, of each kind, to the inner or the outer, through an `if`,
  an `else`, a modifier and a labelled bare block; what is new each
  time round; and every operator of steps 1 to 5 run again and again
  in a loop with its operands' kinds changing each time), and 13
  programs that fault once each, 720 to 732.
- **The compiler went green on all 17 the first time it ran.** The
  runtime is untouched. The parser has the loops, a label, `last`
  and `next` as statements and the two modifiers; the resolver ties
  each `last` and `next` to its loop and makes the three refusals
  (none round it, no loop of that name, a bare block in the way:
  D59); the checker holds a loop's test to D53 and a `for`'s parts
  to D60. The C is `for (;;)` with the test inside it, the block in
  a C block of its own, and a `goto` for each `last` and `next`: the
  first jumps in the generated C, and the only kind.
- **Where the language faults perl may carry on, and then a loop
  never ends** (T131). The model's first fault test for an
  overflowing counter was `while ($i > 0) { $i++; ... }`: the
  language stops at the overflow, and perl goes on as an unsigned
  integer and then a float, for ever. Run against perl it wrote 19
  GB to disk in two minutes before it was stopped by hand, and took
  the machine's memory with it. So: a fault test's loop is counted by
  something the fault doesn't touch; and **the harness no longer
  trusts that**. `t/run.sh` stops a test that prints past 8 MB, and
  `t/checks.py` stops perl at 16 MB, each by the system's own limit
  on a file's size; `t/harness/run.test.ts` and
  `t/checks/same-prints-for-ever.pl` make both bite, with the
  watchdog on time that was there already.
- **A fault's line** is the line perl warns or dies at in 9 of the
  model's 13 fault tests. Two differ, a `while`'s and an `until`'s
  test after the first time round, where perl names the last
  statement the block ran (T124, D62) and the language names the
  loop; and at the two overflows perl says nothing.
- **`$done and last;` has a message of its own**, since it is the
  commonest thing D62 cuts: `last is a statement, not a value: write
  'last if ...;'`.
- **The compiler was broken 49 ways on purpose**
  (`briefs/step6-mutations.py`, which compiles and runs the refused
  tests too, a resolver and a checker being half refusals; each run
  has ten seconds and a limit on what it may print, since a broken
  loop may never end). 46 were caught the first time. The three that
  weren't were holes in the tests, each closed: a fault under a
  `while` modifier whose statement begins on an earlier line (743),
  D53 in a `for`'s test (790), and a `my` in a modifier's test (791).
  Step 5's unseen breakage, a `my` not made undef again each time
  round, is caught now, by 702 and 730.
- 740 to 742 are by hand with perl's answers (how loops are written;
  which variable a name means in and round one; a dozen small
  programs, FizzBuzz to Newton's square root, which the language can
  now say); 743 is a fault whose line is the point; 750 to 791 are
  the 42 refusals, each with what perl does in its comment, run to
  write it.
- **No adversarial review**, as the proposal said: the step is
  medium, and adds no value and no arithmetic. What stands in for one
  is the model's fourth test, the operators run again in a loop:
  nothing turned on an operation having run before.

**Proposed 2026-11-25, and agreed the same day: Stevan took the
recommendation on each question below, which are now D58 (Q1), D59
(Q2), D60 (Q3), D61 (Q4) and D62 (Q5, what had nothing to choose).**
The text is kept as it was proposed. Everything here about perl was run under
5.42.0 and is in `briefs/claims.py` (31 rows, `T32-next` to
`PLAN6-cut`). Traps: T32, T64, and T119 to T124, found writing this.
The outline this replaces said: `while`, `until`, their postfix
forms, the C-style `for`, `last` and `next`, labels; a bare block as
a loop that runs once (T32); the comma in a C-style `for`'s slots
only; `do BLOCK while` if wanted (T64).

#### The picture

Step 5 gave a program places and choices. This step lets it **go
round**.

```
 while (TEST) { ... }        test, block, test, block, ... until the test fails
 until (TEST) { ... }        the same, until the test holds
 for (FIRST; TEST; EACH) { ... }
                             FIRST once; then test, block, EACH, test, block, EACH, ...
 $i++ while $i < 10;         one statement, round and round: test first
 last;   next;               out of the loop; on to its next time round
 OUTER: while (...) { while (...) { next OUTER; } }
```

A loop is three places a program can be sent to, and that is all the
compiler adds:

```
           +--> TEST --false--------------------------+
           |      | true                              |
           |    BLOCK  ... next; --+   ... last; -----+
           |      |                |                  |
           |      v                v                  v
           +--- EACH <-------------+               after the loop
```

`next` goes to EACH (which is nothing in a `while`), `last` goes to
after the loop, and the end of the block goes to EACH too. A label
says which loop's two places are meant. **The runtime gains
nothing**: every operation a loop runs is one steps 1 to 5 already
have.

Two things that were true by construction until now have to be made
true:

**A variable declared in a block is new each time round.** perl makes
a `my` in a loop's block, or in a `while`'s condition, undef again on
every pass (T119). In the generated C it is a local declared inside
the loop's C block with its undef, so it is; but step 5's mutation
run could not see a compiler that got it wrong, and this step's
tests must.

**The same operation now runs more than once.** A value has no past
here; in perl an *operation* has one too, a scratch value of its own
that it reuses each time it runs. Nothing known turns on it, and the
model will ask anyway: every edge table of steps 2 to 5 again,
inside a loop, with the kind of each operand changing from one time
round to the next.

#### The language at step 6

- **`while (TEST) { ... }`** and **`until (TEST) { ... }`**. The
  test is a test as an `if`'s is: D53 holds (`while ($x = 5)` is
  refused; perl warns of it in all four kinds of loop), and a `my`
  may stand in it, visible in the block, new each time round, gone
  after the loop.
- **`for (FIRST; TEST; EACH) { ... }`**: the C-style loop. Each part
  may be empty; no TEST is true, so `for (;;)` runs until a `last`.
  FIRST and EACH are what a statement may be: an assignment or a
  step, and in FIRST a `my`, which is one variable for the whole
  loop and gone after it (Q3 for the comma).
- **`STATEMENT while TEST;`** and **`STATEMENT until TEST;`**: the
  test comes first, so `say $i++ while $i < 3;` prints nothing when
  `$i` is 5. The statement is `say`, `print`, an assignment or a
  step, as under `if`, and one modifier to a statement.
- **`last;`** and **`next;`**, each with a label or without, and with
  an `if` or `unless` modifier: `last if $i > 5;`, `next OUTER
  unless $ok;`. In a C-style `for`, `next` runs EACH and then the
  test.
- **Labels** (Q4).

Left for later, and refused: `foreach` and `for` over a list, with a
variable or without (9, 10), and postfix `for` (10); `do BLOCK`, so
`do BLOCK while` (Q1); `redo`, `goto` and `continue` blocks (cut);
`last` and `next` anywhere but in a loop of their own, which until
subs (8) means anywhere outside one.

#### The questions

**Q1. `do { ... } while (TEST);`**, the loop that runs its block
before the first test (T64). It is not a loop to perl: it is `do
BLOCK`, an expression, with a `while` modifier that perl special-
cases to test afterwards. So `last` and `next` in its block don't
see it. They leave the loop *round* it, in silence, or with none
round it die as they run (`Can't "last" outside a loop block`).
(a) **Recommended: leave it out for now.** `do BLOCK` is its own
construct with a value and a context (D18), and belongs with whatever
step takes it. The loop is written `while (1) { ...; last unless
TEST; }` in the meantime.
(b) Take it at this step, as a loop form of its own, with `last` and
`next` refused inside its block unless they are in an inner loop.
More surface, for one trap fenced off.

**Q2. `last` and `next` in a bare block** (T32). To perl a bare
block is a loop that runs once. So `while (...) { { last; } say
"still here"; }` never leaves the `while`: the `last` leaves the
inner braces, and so does a `next`. `if` blocks are not loops, and
there `last` does what it looks like. This is the trap in the step,
and perl says nothing about it.
(a) As perl, which is the plan's reading and what T32's row says:
agree. It keeps the idiom of a block one can jump out of, `{ ...;
last if $done; ... }`.
(b) **Recommended: refuse a `last` or `next` with no label when the
nearest thing round it that perl counts as a loop is a bare block.**
The message says which braces it would leave, and to label the loop:
`W: while (...) { { last W; } }` is the `while` to perl as well. A
bare block is then a scope and nothing else, which is all step 5 made
it. This is T25's and T107's habit: where the reading a person takes
and perl's differ in silence, refuse. It reverses the plan's reading,
and since (a) accepts strictly more programs, it can be reversed
later without breaking one.

**Q3. The comma in a C-style `for`** (T122). `for (my $i = 0, my $j
= 9; $i < $j; $i++, $j--)` is the two-ended loop, and the only place
the outline lets a comma operator in.
(a) **Recommended: in FIRST and EACH only, joining what could each
be a statement**: assignments, steps, and in FIRST a `my`. Not in
the TEST, where perl tests the last part alone and warns that the
others are useless.
(b) No comma: one expression to a part. Simpler by a little; the
two-ended loop becomes a `while` with its steps in the block, where
a `next` then skips them.

**Q4. Labels** (T121). `OUTER: while (...) { ... next OUTER; ... }`.
perl takes a label on any statement, in any case, checks nothing as
it compiles, and looks the name up when the `last` runs: a wrong
name is a death in the middle of a run.
(a) **Recommended: labels now, cut down to what they are for.** A
label goes on a `while`, `until` or C-style `for`, one to a loop,
written in capitals, digits and `_`, hard against its colon. `last
NAME` and `next NAME` must name a loop that is round them, or the
program is refused as it compiles. Of two loops with one name the
inner is meant, as in perl. Not on a bare block (the surface cuts
that already), not on `if` or any other statement.
(b) No labels until something needs them. Then Q2's (b) has no way
to say "the outer loop" from inside a bare block, so (b) here goes
with (a) there.

**Q5. Nothing to choose, worth your eye.**
- **`last` and `next` are statements, not expressions** (T120). perl
  takes `$done and last;`, `$x ? last : next;`, `my $v = last;`,
  `last + 1;` (which dies looking for a loop called `1`) and `last
  $name;`. Here: `last;`, `last NAME;`, and each with an `if` or
  `unless` modifier, which says everything the first two do. It
  follows from D56, a statement being one thing; it is also the one
  item on this list that cuts an idiom people write (`... or next;`).
  `or die` comes with `die` (15), and that is the place to ask
  whether `or next` comes with it.
- **A `my` new each time round** (T119), as above: in a block, in a
  `while`'s or `until`'s test. In a C-style `for` a `my` is in FIRST
  only: perl takes one in the TEST or EACH too, and nobody means it.
  A `my` under a `while` or `until` modifier is refused, as under
  `if`.
- **`while ()` is refused** (T123): it is `while (1)` to perl, where
  `until ()` doesn't compile. `while (1)` or `for (;;)` says it.
- **The line a fault names** (T124): in a loop's test or its EACH,
  the line of the `while`, `until` or `for`; under a modifier, the
  line its statement starts on. perl agrees for `for` and for a
  modifier. For a `while`'s test it agrees the first time and after
  that names the line of whichever statement the block ran last,
  which is an accident of how it keeps its place and not something
  to copy. The tests check a fault's line by hand; perl's warning
  line was never part of what the oracle compares.
- **A program can run for ever now.** `t/run.sh` already stops a
  test after `TIMEOUT` seconds and fails it; this step makes that
  check fail on purpose, with a loop that never ends, before
  trusting it.
- **No collector until step 7**: a string made in a loop stays until
  the program ends. Nothing a program can see, short of running out
  of memory; the model keeps its loops short, and step 7 is next for
  this reason.

#### The build, once the questions are answered

- **`t/models/loop.py` first, red before any code**, on `var.py`:
  each kind of loop taken no times, once and many; `last` and `next`
  from each depth, through `if` blocks and (by Q2) bare blocks, with
  labels and without; `next` in a C-style `for` reaching EACH; a
  `my` in a block and in a test, read each time round before it is
  set; the edge tables of steps 2 to 5 inside a loop, the operands'
  kinds changing each time round. Fault tests: a fault the third
  time round, with what the first two printed before it; in a test
  the first time and a later time, in EACH, under a modifier, each
  for its line.
- **By hand, with perl's answers**: the shapes (`while` after `}`
  with no semicolon between, a label and its loop on two lines, an
  empty block, empty parts of a `for`); nested loops with one label
  twice; each refusal with what perl does in its comment.
- **Lexer**: nothing new but the words; the colon is there already.
  **Parser**: the three loops, a label before one, `last` and
  `next`, the parts of a `for` and their commas, the two new
  modifiers. **Resolver**: a loop's scopes (a `for`'s FIRST is round
  its TEST, EACH and block); each `last` and `next` to its loop, by
  label or nearest; the refusals for one with no loop, or a name
  that isn't round it, or (Q2) a bare block in the way. **Checker**:
  D53 in a loop's test; where a `my` may stand. **Generated C**:
  `for (;;)` with the test inside it; the block in a C block of its
  own, so its variables are made again each time round; `last` and
  `next` as `goto` to a label after the loop or at the end of its
  block, since C's own `break` and `continue` reach only the nearest
  loop. D31's "no `goto`" was for an operand that may not be worked
  out; this is the first jump, and the only kind. **Runtime**:
  nothing.
- **Break it on purpose**: step 5's unseen mutation first (a `my`
  not made undef again), then each jump sent to the wrong place,
  each test turned round, EACH skipped by `next`.
- **Review**: the rule asks for an adversarial review of a *large*
  step's proposal, and this one is medium, with no new values and no
  new arithmetic. None is planned. The step 5 review came in after
  this was written, and touches it in two places: T128's rule (a
  modifier after `say (...)` is on the bracket's line) goes for
  `while` and `until` as it does for `if`, and D53's constant is
  what perl folds to one, in a loop's test as anywhere.
- Leave out: everything listed above as later.

### 7. The collector (done)

Referee: none; the knobs are the test. Size: large.

**Built 2026-11-25**, by Fable 5.2 (the size the line asks for), as
agreed below, and with these differences and findings:

- **The cap first, then tests that were red, then the collector.**
  The knobs and the cap went in alone (a count and a fault). 800 to
  805 each make a gigabyte of strings under a cap of 16 MB, one for
  each way garbage is made, and with nothing freed each ended in
  `out of memory`; 806 and 807 are the cap's own faults. The
  collector turned them green, and changed no byte of what the 462
  tests before them print.
- **What was built is what D66 says**: every variable and temporary
  is a slot of its function's frame (`f[3]`, where `v3_x` and `t2`
  were C locals), a variable's slot its depth among those in scope;
  the mark walks every slot of every frame and the sweep frees what
  it didn't reach; a number as a string is on the C stack, so each of
  the five functions that allocate does so once, last; a string read
  after it was collected is `internal:`, checked in each of the five
  places a string's bytes are read and again after the allocation in
  the four functions that read an operand after allocating.
- **Measured.** A loop that makes a gigabyte of strings a kilobyte at
  a time peaks at 13 MB and takes 2.4 seconds, with the knobs off or
  with a collection at every allocation. The whole golden suite takes
  86 seconds under stress 1 with poison and 83 with the knobs off: so
  D64's default costs four in a hundred, today. It will cost more
  from step 9, as the review said.
- **The runtime's own tests in C** (`runtime/tests/collect.c`, 12 of
  the unit tests): what a slot keeps and what is freed, every frame,
  a frame that opens empty and one left open, each knob and what a
  bad value does, the policy with no knob, and a dead string read
  each way. Every count in them was worked out by hand before the
  program was run, and each was right: 100 collections in 100,000
  kilobyte strings, and 701 strings on the heap at the end.
- **The collector and the code generator were broken 47 ways on
  purpose** (`briefs/step7-mutations.py`; a broken runtime is linked
  with each test's C as first compiled, a broken compiler compiles
  each again; the runtime's own tests run against each copy). 45
  were caught the first time. The two that weren't were tests that
  did not test what they were written for: the test of a frame
  opening empty filled its slots with a pattern the collector skips,
  and 810's string was not in the frame's last slot. Both put right,
  and the last slot is now seen by a golden test as well as by C.
- **One expected output of mine was wrong**, worked out by hand and
  corrected by hand: 807's loop makes two kilobyte strings each time
  round, not one, so its cap is reached at about 950 and not 1,900.
- **`make sanitize` runs the suite twice** now: with poison on, as
  every test runs, where the runtime itself sees a dead string; and
  with it off, where the memory is really freed and the sanitizer
  sees a use of it.
- **The knobs are said in one file**, `t/knobs.sh`, which `t/run.sh`
  sources and `t/checks.py` and the mutation scripts read, so a
  test's binary runs the same way wherever it is run.
- Left for their steps, as D66 lists: marking through a value that
  holds values, and a mark stack (9, 13); a variable that outlives
  its frame (14); unwinding at a caught `die` (15); a heap for each
  context (29). And from the review: step 8's limit on recursion
  must count a frame's bytes, not calls; step 9 must say that a stale
  slot can hold a whole array.

**Proposed 2026-11-25, amended the same day by its adversarial
review, which could not break its rule and corrected a good deal
round it ("What the review found", below; the text here is as
amended), and agreed: Stevan took the recommendation on each
question, which are now D63 (Q1), D64 (Q2), D65 (Q3) and D66 (Q4,
what had nothing to choose).** D26 is decided and is not reopened here: a
precise, non-moving mark and sweep, its roots on a shadow stack the
generated C maintains, with a stress interval, poison and a heap cap
from the start; no reference counts, so no `DESTROY` and no `weaken`.
This is how. The outline it replaces said: every earlier golden test
under stress 1; a loop that allocates a gigabyte of strings under a
16 MB cap; `make sanitize`; before arrays, so that every container
after is written with roots from its first line.

#### The picture

**This step changes nothing a program can print.** It is the first
step with no language in it and no perl to say what is right. What
changes is that a program which makes a gigabyte of strings, a
kilobyte at a time, runs in a few megabytes and not in a gigabyte.

Today every string a program makes goes on one list and stays there
until the program ends. After this step the runtime can tell which
strings the program can still reach, and frees the rest:

```
   the generated C                          the heap
  +------------------------------+
  | frame of curly_main          |         +-----------+
  |  slot 0   $total   Int 15    |    +--> | "abcabc"  |  reached: kept
  |  slot 1   $name    Str  -----+----+    +-----------+
  |  slot 2   $line    Str  -----+----+    +-----------+
  |  slot 3   t1       Str  -----+--+ +--> | "x: 15"   |  reached: kept
  |  slot 4   t2       undef     |  |      +-----------+
  +------------------------------+  |      +-----------+
     every variable and every       +----> | "x: "     |  reached: kept
     temporary of the function             +-----------+
     is a slot the collector               +-----------+
     can see                               | "old"     |  no slot points here: freed
                                           +-----------+
  constants ("abc" in the source) are not on the heap, and are never looked at
```

A collection is two walks. **Mark**: every slot of every frame; a
slot that holds a heap string marks it. **Sweep**: every string on
the heap's list; one that wasn't marked is freed. Strings hold no
other values, so marking goes no deeper yet; arrays, hashes and
closures will each add how to find what they hold, and that is why
this comes before them.

The whole of the step is one rule and the three places it has to be
made true:

> **A value the program can still use is in a slot, at every moment
> a collection can happen.** A collection can happen only inside an
> allocation.

1. **The generated C.** A variable and a temporary are C locals
   today, which the collector can't see. They become slots of one
   array per function, linked from the context. D31's shape already
   has every result stored before the next operation begins, so the
   change is where a value lives, not what the code does.
2. **Inside the runtime.** `"n = " . $n` allocates twice today: a
   string for the number, and then the answer. The first is held only
   in a C local of the runtime when the second is allocated, and a
   collection there would free it. The cure is to stop allocating for
   a conversion: a number as a string is at most 22 bytes, and can
   sit on the C stack for as long as the operation runs (a *scratch*
   string: neither on the heap nor a constant, flagged as neither,
   and never the value a function returns). Then **every runtime
   function allocates at most once, and it is the last thing it does,
   or it holds what it has made in a frame of its own**. Today all
   five that allocate are of the first kind; the second is for steps
   9 and 10 (`split`, `sort` with a block, building a list), so the
   frame is something runtime C can open too, from the start.
3. **Between the two.** A fresh string is in a C return value for
   the instant between `rt_concat` returning and the assignment to
   its slot. No allocation can fall in that instant, because the
   generated C never passes one call's result straight to another
   (D31).

Nothing proves the rule but the knobs, which is why D26 has them:

- **Stress**: a collection at every allocation (or every nth). A
  root that is missed is then missed the first time it could matter,
  not on the day the heap happens to fill at the wrong line.
- **Poison**: a freed string is overwritten and marked dead, and
  under the knob its memory is never handed out again. Anything that
  still points at it and reads it stops with `internal: a string was
  used after it was collected`, where a plain `free` would let it
  read whatever was put there next. Two things make that true, and
  the review found both missing: the runtime reads a string's bytes
  in three places today, not one, so they go through one accessor
  that checks; and an operation that allocates and *then* reads its
  operands checks them again after the allocation, since under
  stress that allocation is the collection that killed them.
- **A heap cap**: a program that would hold more than the cap after
  a collection faults with `out of memory`. What is held counts the
  poisoned dead too, or a runaway loop under poison never reaches
  it. A loop that makes a
  gigabyte of garbage under a 16 MB cap passes only if the garbage
  is really freed, so this is the one way a golden test can see the
  collector work.

#### What changes

- **`rt.h`**: a frame (`{ previous frame, how many slots, the slots
  }`) and the context's list of them; a heap string gains a header
  (the next string, its size, a mark), and a constant's `rt_str` a
  flag that says it is one; the context gains the heap's list, its
  counters and the three knobs. D28 holds: none of it is global.
- **Generated C**: each function opens a frame for all its variables
  and the most temporaries any one statement needs, zeroed (a zero
  tag is no value, and is skipped), and closes it on the way out.
  `v3_x` and `t2` become `f[3]` and `f[9]`. A variable's slot is its
  depth among the variables in scope, so a block's slots are used
  again by the next block.
- **Runtime**: `str_new` is where a collection may start, before it
  allocates; conversions go to the C stack; the mark and the sweep,
  about a hundred lines; the knobs read from the environment once,
  as the program starts.
- **Every operator still checks its operands' tags**, and the one
  place a value becomes a string to read checks that it wasn't
  collected.

#### The questions

**Q1. How the knobs are set.** They have to reach a compiled program
somehow, and "you are about to add an environment variable" is a
point the process says to stop at.
(a) **Recommended: three environment variables that every compiled
program reads as it starts**: `CURLY_GC_STRESS=N` (a collection at
every Nth allocation; unset, the ordinary policy), `CURLY_GC_POISON=1`
and `CURLY_HEAP_CAP=BYTES`. The binary that is tested is the binary
that ships, and one build can be run every way. The cost is that
they are part of what a program is: anyone can slow a program with
the first, and stop it with the third, from outside. None changes
what a program prints short of `out of memory`.
(b) Flags to `curlyc`, baked into the binary. The suite compiles
every test again for each setting, and what is tested is a different
binary from what ships.
(c) A test build of the runtime only (`-DRT_KNOBS`). The same, and
the shipped runtime's collector is then code no test has run.

**Q2. `make test` under stress.** A golden test finds a missed root
only if a collection falls between the allocation and the use, and
under the ordinary policy a small test never collects at all.
(a) **Recommended: `t/run.sh` sets stress 1 and poison for every
golden test**, as the place where what every test assumes of the
runtime is set; a test that is about the cap or the ordinary policy
says so in its `# env:` header. One run, the strongest one. The cost
is time, and the review measured it on a prototype: nothing yet
(every test in under a second, collecting always or never; the
largest frame is 30 slots). It will cost from step 9, when a
collection walks every live value. A test that is too slow then
raises its own interval in its `# env:` header; the default stays
1, because coverage falls fast with the interval (with every root
missed, intervals 1, 2, 3 and 10 turn 78, 64, 52 and 31 tests red).
(b) `make test` plain, and `make stress` beside `make sanitize` as
something to run before calling a runtime change done. Faster, and
it will be skipped.

**Q3. A cap by default.** With no cap a program takes memory until
the machine says no, which on a shared machine is everyone's
problem (step 6's runaway test took this one down, by disk).
(a) **Recommended: the language has no cap of its own, and
`t/run.sh` gives every test one** (256 MB, far above any test), so a
test that runs away faults with `out of memory` in a second and
takes nothing with it.
(b) A default cap in the runtime, say 1 GB, raised by the variable.
Safer for a stranger's first program, and one more way a correct
program stops.
(c) No cap anywhere unless a test asks.

**Q4. Nothing to choose, worth your eye.**
- **"Precise" is about what a slot holds, not about whether it will
  be used.** A variable keeps its last string alive until its slot
  is given something else or its function returns, and so does a
  temporary: after `$s = $x . $y;` the string is in `$s` and in the
  temporary it came through, and `$s = "";` frees nothing until a
  later statement uses that temporary. No analysis of what is still
  wanted. What is kept that nothing can reach is bounded by the
  slots of the frames that are open, times the largest value: small
  now, and from step 9 a stale slot can hold a whole array, which
  that step has to say.
- **The ordinary policy**, when no knob is set: a collection when
  the bytes allocated since the last one pass the larger of 1 MB and
  what was live after it, so the heap at most about doubles between
  collections. It is the policy every shipped program runs and the
  one the suite under stress never does, so it has a test of its own
  in C, with no knobs.
- **A number as a string no longer allocates**, anywhere: comparing,
  joining, measuring. It is the cure for (2) above and it also takes
  most of the garbage out of arithmetic-heavy string code.
- **`out of memory` is a fault like any other**, with the line of
  the statement, when `malloc` refuses or the cap is passed after a
  collection. perl's own death for lack of memory is outside what
  D12 promises (D46), so there is nothing to agree with.
- **The collector's failures are `internal:` errors**, not faults: a
  string used after it was collected is a bug in the compiler or the
  runtime, never in the program, and says so, with exit status 2 as
  the compiler's own internal errors have.
- **No finalisers**, as D26 says; nothing runs when a value dies.
- **What this leaves for later steps, by design**: marking through
  a value that holds values, and a mark stack so that a long list
  doesn't overflow C's (arrays, 9, and references, 13); a variable
  that outlives its frame (closures, 14); unwinding the frames when
  a `die` is caught (15); a heap for each context (29). Each has a
  place to go in this shape, and none is built now.
- **No model.** There is no second derivation of what a collector
  should free: any program must print the same whatever is freed or
  kept. The tests are the knobs over everything already tested, the
  cap tests, and the runtime's own tests in C.

#### The build, once the questions are answered

- **The cap first, and then tests that are red before the
  collector**: the cap is a count and a fault and needs no
  collector, and without it a gigabyte loop today just takes a
  gigabyte. Then the cap tests. Loops that make a gigabyte of
  strings in pieces, each under a 16 MB cap, one for each way
  garbage is made: a temporary in an expression, a variable given a
  new value, a `my` in a loop's block, a string grown and cut back
  (kept under half the cap: old and new both exist inside `.=`), a
  number joined to a string; and beside each, what must *not* be
  freed: a string held in an outer variable across a million
  collections, read at the end. They are `same` tests (perl runs
  them too), and with the cap and no collector each ends in `out of
  memory`. And one `fault` test that holds more than the cap live
  and must fault: without it nothing shows the cap is counted.
- **The runtime's own tests in C** (`runtime/tests/`): frames built
  by hand; make, drop, collect, count; a string in a slot survives,
  one in no slot doesn't, a constant and a scratch string are never
  touched; two frames, with a string only in the outer; a frame
  opened by the runtime itself; the ordinary policy with no knobs,
  100 MB of garbage and the counters; each knob, and what `0`, `-1`,
  `abc` and nothing do as its value. `rt_run` stops with `internal:`
  if a frame is still linked when the program's body returns.
- **Tests written for what the suite cannot see by luck**: the last
  temporary of the statement that has the most, and the deepest
  variable, each holding a made string read after two more
  allocations (no golden test today turns red when the last
  temporary slot is left out of the mark).
- **Every golden test of steps 0 to 6 under stress 1 with poison**,
  byte for byte what it prints today; under gcc, clang, and the
  sanitizers, whose own check for a use after a free needs the
  poison's quarantine off, so both ways.
- **Break it on purpose**, the collector: a slot left out of the
  mark, each kind (a variable, a temporary, the first slot, the
  last); a frame not linked, or not unlinked; only the newest frame
  marked; the sweep freeing what is marked; the marks not cleared; a
  constant treated as heap; a conversion allocating again; the cap
  not counted; the ordinary policy never collecting, or its
  threshold not growing. **And the code generator**, where most of
  the change is: a `my` that doesn't make its slot undef;
  temporaries that begin one slot early; a frame one slot short; a
  block's variable given a slot still in use. Each must turn a test
  red.
- **The knobs wherever a test's binary runs**, not only in
  `t/run.sh`: `t/checks.py` runs fault tests itself, and the
  mutation scripts run binaries. One place says what the knobs are.
- **An `internal:` error flushes what the program printed first**,
  and the quarantine is freed on every way out, or the sanitizers
  report a leak on each fault test.
- **An adversarial review of this proposal**, started with it, as
  the rule for a large step asks: a sequence of operations that
  frees a string still in use, or keeps garbage without bound, under
  this design.
- **Measure**: the suite's time plain and under stress, and the
  gigabyte loop's time and peak memory, into this section.
- Leave out: everything listed above as later; any change to what a
  program means.

#### What the review found

A reader with this proposal and the code, who also built the design
as a prototype (`briefs/step7-review/`: `proto.py` patches a copy of
the runtime to collect before every allocation and poison what is
unreached, and rewrites each test's generated C to frames by macros).
All 275 golden tests that compile print what they print today under
it.

- **The rule was not broken.** No program and no path through the
  runtime frees a string in use. Of 653,853 lines of generated C,
  every runtime call's result is the whole right side of an
  assignment to a temporary or a variable, every argument is a slot,
  a pointer to one, or a constant, and no temporary is live across a
  nested statement. With conversions on the C stack there are five
  allocation sites, each once and last.
- **Four things the proposal had wrong about today's code**, put
  right above: the number of allocations in its own example; the
  "one place" a string is read (three); "at once and every time"
  for poison (70 of the 78 tests that turn red with every root
  missed printed poisoned bytes and no `internal:` line, and one
  probe stayed green); and "today each ends in `out of memory`"
  (there is no cap today).
- **Poison with a cap that counts only the living never stops a
  runaway**: the suite's own default settings, as Q2 and Q3
  recommend them, together. The cap counts the dead.
- **Holes in the test plan**, ten, each taken above: the last slot;
  variables hidden by the stale temporary beside them; a cap that is
  never seen to trip; an ordinary policy nothing runs; one function
  and so one frame until step 8; mutations for the code generator;
  the knobs' own parsing; and the places a binary runs that are not
  `t/run.sh`.
- **For the later steps**: the second half of the rule for runtime
  functions (above); a per-test interval, not a global one; and step
  8's recursion limit must count a frame's bytes, not calls, since
  frames differ in size.
- **Not checked by it**: the cap and the ordinary policy (its
  prototype has neither); a chain of frames, frames on the C stack,
  or state in the context (its frame is one static array); clang and
  the sanitizers; a gigabyte loop.

### 8. Subs (done)

Referee: perl. Size: large.

**Built 2026-11-25**, by Fable 5.2 (the size the line asks for), as
agreed below and as D67 to D73 have it, and with these differences
and findings:

- **The model first, red before any code** (`t/models/sub.py`,
  commit 2545ef2), on step 6's: a call is a Python call with its
  context, a `return` an exception, an argument a place that is read
  when its parameter's turn comes. It writes 900 to 904, about 1,100
  lines on which perl 5.42 agrees with it (every form of parameter
  and default with each kind of value; what is read when; recursion,
  99 deep at the most; context; and the operators of steps 1 to 6 on
  values that came through a sub), and 21 programs that fault once
  each, 919 to 939. **perl agreed with the model on all five the
  first time they were compared**, once the model's own layout of a
  `return` was right; and every fault test's output is the start of
  perl's, with perl's line where perl has one.
- **The compiler went green on all 25 the first time it compiled
  them.** The parser has `sub`, a signature, `return`, a call and
  `no`; the resolver gives each sub a function of its own, ties each
  call to its sub, and gives the file's variables slots of their
  own; the checker has D69's walk and T143's refusals; the code
  generator writes a C function for each sub. The runtime gained
  the count of open frames, the stack check, and two faults that
  take a name: no operator.
- **D67 changed what was built**: there is no count for each sub,
  and nothing happens at 100 calls deep. `no warnings 'recursion';`
  is a pragma that does nothing here. 942 goes 3,000 deep with it.
- **The limit, measured where it is.** A call of the smallest
  recursive sub (`depth`, 6 slots) counts 1,120 bytes, so 3,743 of
  them may be open: 943 makes exactly that many and prints, 944
  makes one more and faults, at the line worked out by hand, under
  gcc, clang and the sanitizers. The runtime's own test
  (`runtime/tests/deep.c`) has the numbers with no compiler in the
  way: 4,096 frames of no slots, and not 4,097; and a program given
  a 4 MB stack stops before it starts.
- **By hand**: 940 to 942 with perl's answers (a dozen small
  programs, factorial to the Tower of Hanoi; how a sub and a call
  may be written; deep recursion); 943 to 946, the limit from both
  sides and two faults whose line is the point; 950 to 999, fifty
  refusals (and 947 and 948, from the mutation run), each with what perl does in its comment and its line,
  column and message worked out before the compiler was run. 33
  were right. Of the 17 that weren't, two were the builder's own
  miscounted columns; one was the lexer refusing `v65(` before the
  parser could, with a message of its own; **and 14 were one rule
  the builder had forgotten: every statement ends in a semicolon,
  the last in a block too (step 5, t/604), so `sub f() { return 1 }`
  is refused**, and so was every one-line sub in the proposal's own
  examples. The rule stands; it is worth Stevan's eye now that subs
  make it bite (below).
- **A test of the builder's that perl rejected**: 940's Collatz
  count of 27 is 112 calls deep, and perl warned, which the oracle
  check would not have. It counts from 7 now.
- **One refusal D69 makes that the proposal didn't spell out**:
  `$x .= set();`, where `set` can change `$x`. The left of `.=` is
  the first piece of a row (D57), so it is refused (988), though the
  generated C would have agreed with perl there.
- **A call may be a part of a `for`**, `for (init(); ...; step())`,
  where D60 had refused whatever only has a value: a call is
  something done. It is void there, as the review said (D7 of its
  findings).
- **A sub's name is refused where it is defined**, by the parser,
  so that `sub q(...)` is what the message is about and not the
  first `q(5)`. A word perl has no meaning for, at the head of a
  statement with no bracket after it, is now told that a call has
  brackets.
- **The runtime and each pass were broken 81 ways on purpose**
  (`briefs/step8-mutations.py`, which runs every test of step 8, the
  refused ones too). 77 were caught the first time. Three were
  holes in the tests, each closed: a last statement that is a call
  handing its context on (919), a default that is not checked (947),
  and a `$` alone outside a signature (948). The last can't be
  caught: a sub that ends in `say` being worth the Int 1 and not
  `true`, which nothing in the language can tell apart.
- **gcc, clang, and the sanitizers with poison on and off**: green.
- Left for their steps: lists in and out of a sub, and with them
  the end of D71's fault and T143's refusals (9, 10); `@rest` and
  `%opts` (10, 12); anonymous subs, closures, a sub in a block
  (14); a caught `die` unwinding frames, and a `return` on its own
  line with its value on the next, where perl names the value's
  line (15); a call that is not a C call (29, D68).

**For Stevan, from the build**: (1) D73, the review's ways out, and
D74, what the build settled, were defaults; he confirmed both. (2) The semicolon before a closing
brace. `sub double($x) { $x * 2 }` is how Perl is written, and it is
refused for want of a `;`. perl takes both. Letting the last
statement of a block go without one is a small change to the parser
and to what step 5 decided; it is not made here. **He asked for it
the same day, and it is D75**: 905 has every shape of it, 604, which
was the test of the refusal, is a `same` test now, and 906 is the
file's own last statement, which still ends in its semicolon.

**Proposed 2026-11-25, by Fable 5.2 (the size the line asks for),
and answered the same day: D67 (Q1: not the recommendation; nothing happens at 100 calls
deep, and `no warnings 'recursion';` is accepted to keep perl as
quiet, so there is no count for each sub to build), D68 (Q2: the recommendation as a default, on
his condition that it box nothing in, which the entry spells out),
D69 (Q3, as recommended), D70 (Q4: not the recommendation; a sub that
ends in `say` is worth `true`, as in perl), D71 (Q5, as recommended)
and D72 (what had nothing to choose). The text is kept as it was
proposed, and **its adversarial review found four ways to be WRONG:
"What the review found", at the end, and D73 for what was done about
each**.** Everything here about perl was run under 5.42.0
and is in `briefs/claims.py` (59 rows, `T1-args` to `T60-label`).
Traps: T1, T19, T28, T31, T55, T60, and T132 to T142, found writing
this. The outline this replaces said: named subs with signatures,
positional parameters and defaults; calls with brackets (D21), before
or after the definition; `return`; recursion; a wrong number of
arguments is a fault; a sub stands at the top of the file and may not
be named for anything perl knows; a sub that ends in a compound
statement has no value; signature placeholders and `//=` defaults;
and that the step decides how deep a program may recurse, how a test
that goes 100 deep is checked, and the hidden context flag.

#### The picture

Until now a program was one run of statements. This step lets it
**name a piece of itself and call it**, and a piece may call itself.

```
 the file                                 as it runs

 use v5.42;                               frames, the newest first
 my $total = 0;       file variables:
                      every sub after      +---------------------------+
 sub add($n) {        them may read        | fact(1)   $n = 1          |
     $total += $n;    and write them       +---------------------------+
     return $total;                        | fact(2)   $n = 2          |
 }                                         +---------------------------+
                                           | fact(3)   $n = 3          |
 sub fact($n) {       parameters:          +---------------------------+
     return 1 if $n < 2;   copies, new     | the file  $total  ...     |
     return $n * fact($n - 1);  at every   +---------------------------+
 }                    call
                                          a call opens a frame; every way
 say fact(3);                             out of the sub closes it
 add(5);
```

A sub is three things the compiler has not had before:

1. **A second function in the generated C.** Step 7 made every
   variable and temporary a slot of its function's frame, so that
   this would be a matter of opening one more: a call opens a frame,
   copies its arguments into the frame's first slots before anything
   can allocate, and closes it on every way out.
2. **A way out from the middle.** `return` leaves from inside any
   number of loops and blocks. It is one `goto` to the one place
   where the frame is closed, the third kind of jump the C has.
3. **Variables that are not the function's own.** A sub reads and
   writes the file's variables, which are slots of another frame.

And one thing perl has that the language has to choose about:
**a program can now run out of something other than memory.** perl
keeps its calls on the heap and has no limit; C has a stack, and it
ends (Q1, Q2).

#### The language at step 8

- **`sub NAME(PARAMETERS) { ... }`**, at the top level of the file,
  among the statements, before or after the calls of it. A signature
  is required, `()` for none. Not in a block, a loop or another sub
  (T31: perl ties a named sub to the first time round, and warns
  `will not stay shared` in a sub).
- **A parameter** is `$name` (required); `$name = EXPR`, `$name //=
  EXPR` or `$name ||= EXPR` (optional: the default is used when the
  argument is missing; with `//=`, also when it is undef; with `||=`,
  also when it is false); or a placeholder, `$`, `$=`, `$ = EXPR`,
  which takes an argument and names nothing. Required ones first
  (perl refuses otherwise). A default is worked out at each call that
  needs it, left to right, after the parameters before it are set, so
  it may read them: `sub f($x, $y = $x * 2)`. `@rest` and `%opts` are
  steps 10 and 12.
- **A parameter is a copy** (D17), and a variable like any other in
  the sub: it may be assigned.
- **The body** is the statements of steps 0 to 6, and `return`. Its
  `my` variables are new at every call. It may name the file's
  variables: those declared by a `my` at the top level, before the
  sub in the file. A `last` or `next` is tied to a loop of the same
  sub or refused (T60, already so).
- **`return;`** and **`return EXPR;`**, with an `if` or `unless`
  modifier or without. A statement, as `last` is (T139).
- **A sub's value**, when it ends without a `return`, is its last
  statement's, if that is an expression (D18): an assignment, a
  step, a call, a `my`, or **a value alone, `$x * 2`, which is now a
  statement in that one place** (perl warns `Useless use` of one
  anywhere else, and not there). A sub that ends in anything else
  has no value (D18, Q4).
- **A call** is `NAME(ARGUMENTS)`: the arguments are expressions
  with commas between, and one comma may follow the last. It is an
  expression, and it is a statement: `add(5);`, with any modifier.
- **Too few or too many arguments is a fault** (D13 has it so; perl
  dies), raised after every argument has been worked out, as perl
  does it, and naming the caller's line, as perl does.

**Context** (D18) starts here, though nothing list-shaped exists. A
call carries perl's three: *void* (`f();`), *scalar* (an operand,
the right of `=`, a test, a builtin's argument), and *list* (an
argument of `say`, `print` or another call). `return f();` and a
last statement `f()` pass on what their own sub was called with; so
do the arms of `? :` and the right side of `||`, `&&` and `//`. A sub
returns one value under all three, with two exceptions that the flag
is for: a sub with no value (Q4) faults unless it was called void,
and a sub that returns nothing (Q5).

#### What perl does that the obvious build gets wrong

Each is a row of `TRAPS.md`, with the program.

- **Arguments are read late too** (T1). `show($x, set())` hands
  `show` what `set` left in `$x`: perl passes the variable and
  copies it as the sub begins. So an argument that is a variable is
  read at the call, after the other arguments have run, which is
  D14's rule and its machinery. A sub's own value is a copy as it
  returns: `get() + step()` is 6 where `$total + step()` is 106.
- **A row of dots and a call** (T132, Q3). `$x . "-" . ch()` is
  `b-c` when `ch` sets `$x` to `b`: D57's trap, through a sub.
- **A sub that returns nothing is no argument at all** (T133, Q5).
  With `sub f() { return; }`, `g(f())` calls `g` with nothing, and
  `g`'s default is used.
- **A call before a variable's `my`** (T134). `bump(); my $x; say
  $x;` with `sub bump() { $x++ }` after it prints 1: at the top
  level a `my` doesn't empty a variable. The generated C sets a
  variable to undef at its `my` today.
- **`-e(2)` is a file test** (T135), not minus `e(2)`: undef, in
  silence, for 26 one-letter names; and `5-f(2)` doesn't compile.
- **How perl reads a call depends on whether it has seen the sub**
  (T136): `say f (1);` compiles after `sub f` and not before, and
  `v65()` is a version string before `sub v65` and a call after.
- **`f(1,,2)` is two arguments** (T137), in silence.
- **A default sees the file's variable of a later parameter's
  name** (T138): with `my $y = 10;`, `sub f($x = $y, $y = 2)` gives
  `10 2`.
- **`return` is an expression to perl** (T139): `my $x = return 5;`,
  `1 + return 2`, `$c and return "t";`, a default that returns.
- **What a sub is worth when it just ends** (T19, T140): its last
  `if`'s test, 1 after `say`, an empty string after a `while`.
- **Two parameters of one name, and a `my` of a parameter's name**
  (T141): perl warns as it compiles, and takes the second.
- **The warning at 100 is counted for each sub** (T142, Q1).

#### The questions

**Q1. Recursion, where perl warns.** perl warns `Deep recursion on
subroutine "main::d"` when one sub has 100 calls of itself open at
once, and carries on. It counts each sub by itself: two subs calling
each other warn at 199 deep, not 100. D15 makes perl's warnings
faults and left this one out for this step to settle. A `same` test
must leave perl's stderr empty (D10), so today no test may go that
deep.
(a) **Recommended: a fault at the 100th open call of one sub, unless
the program says `no warnings 'recursion';`**, which joins D16's
list: one line, with the other pragmas, before the first statement.
Under perl the line silences exactly this warning, so the file means
the same to both, the oracle check keeps its rule that stderr is
empty, and D15 has no exception. It is what Perl programmers who
recurse already write. The fault names the sub and the line to add.
The cost: one more pragma, a count for each sub, and a recursive
program over anything long carries the line. (perl decides by where
the *call* is written, so a pragma inside one block covers the calls
in that block only; a line at the top is the whole file and the only
place it is allowed.)
(b) No fault at 100, and the pragma is accepted only so that a test
can be silent under perl. Kinder, and it is D15's one exception made
permanent: a program perl warns about that runs here without a word.
(c) A fault at 100, always. No pragma, and no recursion over a list
of a hundred things.

**Q2. How deep, at the most.** The C stack ends, so there is a
number whatever Q1 says. Measured (`briefs/step8-stack.c`): a call
of a small sub takes 223 bytes of stack under gcc, 335 under clang,
and about 790 under the sanitizers; each slot of its frame is 16
more. On the 8 MB stack that Linux and macOS both give a program, a
four-slot sub reaches 37,000 calls deep under gcc, 25,000 under clang
and 10,500 under the sanitizers, and then the program dies of a
segmentation fault. The limit has to be the same number on every
build, or a test of it passes on one and not another.
(a) **Recommended: the open frames may hold 4 MB**, counted as 16
bytes a slot and 1 KB a call, which is more than any build measured
takes, so the count runs out while half of the real stack is left.
Past it: `fault: recursion too deep`, at the caller's line. That is
about 3,800 calls deep for a small sub and 2,500 for one with forty
slots. The runtime checks as it starts that the stack it was given
is 8 MB or more, and stops with a message if not, so that the fault
is never beaten to it by a crash. Twenty lines, and no new moving
part. It is far less than perl allows (a million deep took it 0.7
seconds), and it can be raised later without changing what any
program that ran means.
(b) The program's body runs on a stack the runtime makes, 256 MB,
with 64 MB counted: about 60,000 deep. It no longer matters what
stack the program was started with. It is a thread, or a hand-made
stack, on two systems and under the sanitizers; step 29 will want
stacks of its own and could bring this then.
(c) No limit, as perl: frames on the heap and no C recursion. The
generated C would no longer be D31's.

**Q3. D57, now that a call can change a variable.** `$x . "-" .
ch()` reads `$x` after `ch` has run (T132), and the straight-line C
would have joined `$x` and `-` before it. Only a file variable can
be changed by a call: parameters are copies.
(a) **Recommended: refuse a concatenation in which a later piece
calls a sub that can assign a variable an earlier piece reads**,
"can" worked out from the whole program: the sub's own assignments
and steps, and those of every sub it calls. It is D57's rule with
one more way to change a variable, and the same message: make the
change a statement of its own. A closed world (D20) makes it exact
today; step 14's code references will have to say "any sub" where
they can't tell.
(b) Refuse wherever an earlier piece reads a file variable that any
sub assigns and a later piece calls anything. No walk over the
calls; it refuses `$count . ": " . name($k)` in any program with a
sub that counts.
(c) Join a row as perl does. D57 turned this down.

**Q4. A sub that ends in `say` or `print`.** D18 has decided that a
sub ending in an `if`, a loop or a block has no value, and that
using it faults. `say` is left: perl's `say` returns 1, so `my $x =
f();` is 1 when `f` ends in one.
(a) **Recommended: no value, like the rest.** `say` and `print` are
statements here and have never had a value. A sub's value is then a
`return`'s, or a last statement that is an expression, and nothing
else: a `return` under a modifier (`return 1 if $c;` as the last
line gives perl's caller the test's value when `$c` is false), an
`if`, a loop, a block, `say`, `print` all fault if the value is
used, and none if the call was void.
(b) 1, as perl. Then `say` has a value in one place and is a
statement in every other.

**Q5. A sub that returns nothing, where perl wants a list.** `return;`
and a sub with an empty body give undef to a scalar call, in
silence, and that is agreed with. To a list they give no values: so
`g(f())` calls `g` with no arguments, and `say f();` prints an empty
line (T133). There are no lists until step 9.
(a) **Recommended: a fault**, `f returned nothing where a list is
wanted`, until step 10 brings list returns and can agree. It is a
fault where perl is silent, on D15's list of those, and a rare
program: one that passes on or prints the value of a sub that has
none.
(b) Agree now: an argument list whose length is known only as it
runs. That is step 10's work, done early for one case.

**Nothing to choose, worth your eye.**

- **A file variable keeps one slot for the whole run, and its `my`
  no longer makes it undef** (T134): every slot is undef as the
  program starts, and at the top level a `my` runs once. So perl's
  answer is agreed with and nothing is refused. A `my` in a block, a
  loop or a sub is undef at each entry, as now.
- **A sub's name** is ASCII, at most 251 characters, and not: any
  name in perl's own table (every keyword, function and quote
  operator, and the words `use v5.42` brings in: `true`, `trim`,
  `ceil`, `indexed` and the rest); `BEGIN`, `END`, `INIT`, `CHECK`,
  `UNITCHECK`, `AUTOLOAD`, `DESTROY`, `import`, `unimport`, which
  perl calls by itself; `v` and digits (T136). `briefs/step8-names.py`
  asked perl about 3,448 names, each defined and called eight ways,
  before and after the definition: for all but 59 the sub is simply
  called, and each of the 59 is one of those. `x` works in perl, and
  is refused with the rest of its table. Two subs of one name are
  refused (perl warns, and takes the second), and so is a call of a
  sub the program doesn't have (perl dies when it gets there).
- **A minus hard against a one-letter name is refused** (T135): `-
  e(2)` and `-(e(2))` are how to say it.
- **After `say` or `print`, a call's bracket touches its name**
  (T136). Elsewhere a blank or a new line may come between, as perl
  has it either way round.
- **`return` is a statement** (T139): not an operand, not after
  `and`, not in a default, not at the top level. `$c and return 1;`
  gets a message of its own, as `$done and last;` has. `return (5) +
  1;` is 6 in perl, where `say (5) + 1;` is not, so that is agreed
  with.
- **A parameter may not be `$a`, `$b` or `$_`** (D55, and perl
  refuses the last); nor a name used twice in a signature; nor may a
  `my` at the top of the body take a parameter's name (T141). A
  parameter may hide a file variable, in silence, as in perl; and a
  default is resolved before its own parameter exists (T138).
- **A fault's line** is still the statement's (D34), the sub's own
  statement while the sub runs and the caller's again once it
  returns: the generated C stores the line again after each call.
  perl agrees in the cases tried.
- **A value has no past, asked again.** An argument and a returned
  value are copies, as an assignment's is, so nothing new is
  expected; the model will put every edge table of steps 2 to 6
  through a sub, as an argument and as a return, and ask.
- **No model of the limit.** Q2's number is tested from both sides
  in a golden test, under all three builds: the deepest call that
  returns, and one more.

#### The build, once the questions are answered

- **The model first, red before any code** (`t/models/sub.py`, on
  step 6's): a call is a Python call with the flag as an argument,
  and `return` an exception. Its `same` tests: every form of
  parameter and default, with each kind of value; arguments and
  returns read late and copied (T1); recursion, two subs calling
  each other, a call before its definition; `return` out of loops in
  loops; the file's variables read and written from three calls
  deep; each context, passed on through `return f()`, `? :` and
  `||`; and every edge table of steps 2 to 6 through an argument and
  through a return. Its fault tests, each at its edge: one argument
  too few, one too many, with and without defaults; a sub with no
  value used, for each way of ending; whatever Q5 makes a fault; the
  99th call and the 100th (Q1); the deepest call and one more (Q2).
  **A fault test's recursion is bounded** (T131): under perl the
  program must end.
- **By hand, with perl's answers**: the small programs the language
  can now say (factorial, Fibonacci, Ackermann, greatest common
  divisor, a string reversed by recursion, Hanoi counted); and every
  refusal above as a test, with what perl does in its comment.
- **The compiler**: the parser has `sub`, a signature, `return`, a
  call; the resolver gives each sub its scope, ties each call to its
  sub and each `return` to its own, and finds the file variables a
  sub names; the checker has the refusals and Q3's walk; the code
  generator writes a C function for each sub, declared before any is
  defined. `names.ts` gains perl's table.
- **The runtime**: a frame knows its size in bytes and the context
  counts them (Q2); a count for each sub (Q1); the file's slots
  reached through the context (D28: nothing global). No new
  operator.
- **Every golden test under stress 1 with poison**, as D64 has it:
  an argument in flight is the new place a root could be missed.
- **Break it on purpose**: an argument copied after the default
  that allocates; a frame not closed on `return`, or on a `return`
  from inside a loop; arguments worked out right to left; a variable
  argument copied early; the line not stored again after a call; the
  count for a sub not taken down on the way out; the bytes not
  counted; a file variable given a slot a block uses; a default run
  when the argument was given; `//=` treated as `=`; the flag not
  passed through `return f()`. Each must turn a test red.
- **gcc, clang and `make sanitize`**, and Stevan's Mac for the
  limit's test above all: the 1 KB a call is measured on Linux.
- **An adversarial review of this proposal**, started with it: a
  program with a sub in it that would run, not fault, and differ.
- Leave out: lists in or out of a sub, `@rest`, `%opts` (9, 10, 12);
  anonymous subs, `my sub`, closures, a sub in a block (14); `die`
  (15); `Name::f()` (18); any change to what steps 0 to 7 mean.

#### What the review found

A reader with the proposal and perl, before anything was built
(`briefs/step8-review/`: `FINDINGS.md`, the programs it cites with
perl's output, and its two harnesses). Each finding was run again by
the builder and is in `claims.py`. **D73 has what was done about
each**, defaults of the builder's on the safe side, for Stevan to
see.

- **Four ways to be WRONG.** `(...) x N` is a list in an argument, a
  `return` and a last statement, and a call can count it (T143). A
  `//=` or `||=` default runs before the arguments after it are
  copied, so "copies its arguments ... as the sub begins" is not what
  perl does (T144). A last statement under a modifier is worth its
  test (T145), which the proposal said only of `return`. And list
  context goes down through brackets, a unary plus and the right of
  `and` and `or`, none of which the proposal named (T146).
- **Three shapes perl refuses**: `say((f (1)));` before `sub f`, the
  file-handle guess through brackets; `v1_0` as a name; and seven
  loop and branch words that neither list behind the names sweep had
  (T136, T28).
- **Sentences put right**: `-t(2)` is defined; the minus rule is the
  lexer's, wherever a minus is hard against one letter (T135);
  "perl agrees" on a fault's line holds in nine shapes and not for a
  `return` alone on a line with its expression on the next, where
  perl names the expression's line and D34 the statement's.
- **Holes in the test plan**, each a test and a mutation now: the
  order of copies and defaults; a void call still works its value
  out (T148); `my $x += 10;` after a call that set `$x` (T147); the
  walk of D69 through an argument, a builtin, a default and a second
  sub, with two subs that call each other, and the row inside an
  argument, a `return` and a default; the minus rule's seven
  positions and the `say` rule's; the flag for a call in a `for`'s
  parts and under a modifier (void) and in a loop's test (scalar).
- **What held**: late reads in 53 expressions and 28 argument
  shapes; 31 shapes of signature; 24 of what a sub is worth; T134 in
  20 programs; the pragma silences the recursion warning and nothing
  else; 213,685 names of one to three characters, each in 33
  positions the builder's sweep didn't try, both orders; and **a
  value has no past through a sub**: 63 values after nine kinds of
  use, through nine routes, 35 operations on each copy, 136,710
  comparisons of perl with perl, none different.
- **Not checked by it**: the generated C, the collector's roots and
  D68's numbers, nothing being built; clang, the sanitizers, the Mac.

### 9. Arrays and lists (done)

Referee: perl. Size: large.

**Built 2026-11-25**, by Fable 5.2 (the size the line asks for), in
the two sub-steps Q5 asked for, as agreed below and as D76 to D80
have it, with the builder's own defaults in D81 and these findings:

- **9a, arrays and lists. The model first, red before any code**
  (`t/models/list.py`, commit 6d946b0), on step 8's: an array is a
  Python list with a name, a list is the values copied as they are
  met, and the orders of D80 are written out (an assignment to an
  element, `OP=`, a list assignment, a slice of a list). It writes
  410 to 417, about 900 lines on which perl 5.42 agrees with it, and
  20 programs that fault once each, 420 to 439. `t/models/sub.py`
  has D79: 930 to 933, D71's faults, are gone, and a sub that
  returns nothing is no value in a list.
- **The runtime's array** is the collector's second kind of thing: a
  block with its count, its room and storage of its own, which counts
  against the cap. A list is an array with no name, in a temporary of
  the statement that builds it. The kind is a bit of the header's
  mark word, so a string's block is the size it was and step 7's
  numbers stand. Nothing allocates twice: a list is made empty, in a
  slot, and grows by `realloc`, which starts no collection.
- **A call's arguments** are a pointer each when none of them is a
  list, as at step 8, and otherwise one list and a pointer into it
  for each value (`rt_arguments`); either way the sub is handed a
  count and the pointers, and faults for a wrong count itself.
- **D76's walk** is `checkOrder` in the checker: over the parts of
  an expression or a list in the order they run, what each names,
  and whether a later one can change it, through the subs it calls
  (step 8's sets of what each sub changes, which now hold arrays).
- **What the oracle and the sanitizers found in 9a**: `$a['x']`
  warns as perl compiles it, and is refused (the fault test goes
  through a variable); `@a[]` does not compile; `splice` on an array
  that has never held a value did arithmetic on a null pointer, which
  C leaves undefined (UBSan; `shift_values`).
- **9a broken on purpose** (`briefs/step9a-mutations.py`): 66 of 69
  caught the first time. Two were holes, a `splice` whose length runs
  past the end from where it starts, and the left of `||` in a list
  when it is the one given, and 453 closes both; the third was caught
  by a test of step 5's that the script had not been running.
- **9b, `foreach` and the freeze. The model first** again
  (`t/models/each.py`, on `list.py`): 811 to 813, and 35 programs
  that fault once each, 820 to 854, one for every way a frozen array
  is changed, from the block and from a sub, and one for every shape
  that names an array. **T131 came back while it was being
  written**: three of the fault tests pushed onto the array in the
  loop, and perl, which carries on where the language faults, never
  left them. Every change in a fault test's loop is followed by a
  `last`.
- **The freeze is a count on the array**, added to as the loop
  starts, for each array the resolver saw named in the loop's list,
  and taken off on every way out: after the loop's `last_` label,
  before the `goto` of a `last` or `next` to a loop further out, and
  before a `return`'s. The code generator keeps the loops that are
  open round a statement for that. Whatever stores to an array or
  changes its size asks the count first.
- **The loop's list is in a slot of its own**, a declaration no
  program can name, since a statement's temporaries are the next
  statement's too. A loop over one range has no list: two C integers.
- **D77 and the read-only variable** are two walks in the checker.
  D77's is over every scalar anywhere in the list, as its words have
  it, and so it refuses `for my $i (1 .. $n) { $n-- }`, where perl
  would have agreed (T172, D81).
- **T169, found building**: which shapes in a loop's list make the
  element. The fault reaches each of them.
- **9b broken on purpose** (`briefs/step9b-mutations.py`): all 55
  caught the first time it ran; but writing the list of breakages had
  already shown five that nothing would have caught (a change inside
  an expression of the block, in a loop of the sub's own, in the
  third part of a `for`; a string as a counted range's first end; a
  range too long to build), and each got its test before the run.
- **The numbers**: 691 golden tests, 124 unit tests, 609 statements
  about perl; green under gcc, clang, and UBSan with ASan, poison on
  and off.
- **What step 9 hands step 10**: `return` of a list, `@rest` in a
  signature and a list as a sub's last statement are refused still,
  and D79's "one value or none" widens to any number; `$_`, and with
  it `for (LIST)` and the `for` modifier; `map`, `grep` and `sort`,
  which freeze as `foreach` does and are the first to want the
  runtime to call generated code (D68); a slice on the left of `=`,
  `$#a = N`, `exists` and `delete` of an element, `@a` in a string,
  `join`, `reverse`, `wantarray`. The exception D81 leaves open, a
  range's ends in D77, is one line in the checker.

**The proposal, as it was agreed**, with its review's amendments at
the end:

**Proposed 2026-11-25, by Fable 5.2 (the size the line asks for),
and agreed the same day: Stevan took the recommendation on each
question, as the review had amended it, which are now D76 (Q1), D77
(Q2), D78 (Q3), D79 (Q4), and D80 (what had nothing to choose, the
review's amendments, and Q5: two sub-steps). Its adversarial review
found eleven ways to be WRONG: "What the review found", at the end,
says what each is and how the proposal is amended. The text is kept
as it was proposed.**
Everything here about perl was run under 5.42.0
and is in `briefs/claims.py` (52 rows, `T5-more` to `PLAN9-later`,
and the review's 23, `T157` to `T168-repeat`).
Traps: T5, T9, T13, T14, T21, T68, and T149 to T156, found writing
this. The outline this replaces said: `my @a`, literals, elements,
negative indexes, `$#a`, the count in scalar position, list
assignment and swaps, `push`, `pop`, `shift`, `unshift`, `splice`,
ranges, `foreach my $x`, an array as an argument (it flattens);
`return @a` and slurpy parameters wait for step 10; and that the step
decides D17's freezing, `for my $x ($p, $q)`, an index past the end,
slices, a list assignment as a condition, and an element read in an
expression that also removes it.

#### The picture

Until now a variable held one value. This step gives the program
**a row of them, with a name**, and with it the thing Perl is built
round: the **list**, a row of values with no name, which exists only
while a statement is making or using it.

```
 an array: a variable, @a                a list: no variable

   @a  --->  +----+----+----+            (1, 2, @a, f(), 5..7)
             | 10 | 20 | 30 |              |
             +----+----+----+              v   flattened as it is built
              [0]  [1]  [2]              +---+---+----+----+----+---+---+---+---+
              [-3] [-2] [-1]             | 1 | 2 | 10 | 20 | 30 | f | 5 | 6 | 7 |
                                         +---+---+----+----+----+---+---+---+---+
   $a[1]      one element: a value         |
   scalar(@a) how many: 3                  +--> assigned:   my @b = (...);
   $#a        the last index: 2            +--> counted over:  for my $x (...) { }
                                           +--> handed to a sub:  f(...)
                                           +--> printed:   say ...;
```

An array is the first value that **holds values** and the first that
**changes in place**. Both are new to the runtime. The collector has
to follow an array to what it holds, which step 7 was built before
arrays to make room for. And a program can now hold a thing in one
place and change it from another, which is where every question of
this step comes from: perl's lists are rows of *the containers
themselves*, so a `foreach`, an argument, an operand all see a
change made after they were handed their value. D17 decided that
here values flow and containers don't. This step is where that has
to be made true.

The rule for all of it, in one line:

> **A list is a row of values, copied as it is built. Wherever perl
> would have shown a later change through one, the program is
> refused or faults.**

Two ways it is kept: a **freeze**, as the program runs, for
`foreach` (D17: an array that a `foreach` is over can't be changed
until the loop is done); and a **refusal**, as it compiles, for an
element used in an expression whose later part can change its array
(Q1).

#### The language at step 9

- **`my @a;`**, **`my @a = LIST;`**, **`@a = LIST;`**. An array's
  name is its own: `@x` and `$x` are two variables. `@a` and `@b`
  are names an array may have (D55 was about `$a`).
- **A list**: values, arrays, slices, ranges and calls with commas
  between, in brackets; it flattens, so `(1, (2, 3), @a)` is one
  row. One comma may follow the last.
- **An element**, `$a[EXPR]`: the index a whole number, by the rule
  `substr` has for a position. A negative one counts from the end.
  **Reading past either end is undef, in silence, and the array is
  not made longer.** **Storing past the end makes it longer**, the
  gap undef. Storing before the start is a fault (perl dies). An
  element is assigned, stepped and worked on as a variable is:
  `$a[0]++`, `$a[$i] .= "x"`, `$a[5] //= 7`.
- **How many**: `scalar(@a)`, and an array wherever one value is
  wanted: `my $n = @a;`, `"n: " . @a`, `@a + 1`, `if (@a)`,
  `while (@a > 2)`. **`$#a`** is the last index, -1 for none.
- **List assignment**: `my ($p, $q) = LIST;`, `($p, $q) = ($q,
  $p);`, with `undef` for a value to skip, an element as a target,
  and one array last, which takes the rest. The right side is
  finished first. Too few values leave undef; too many are dropped.
- **`push @a, LIST`** and **`unshift`** (each gives the new count),
  **`pop(@a)`** and **`shift(@a)`** (undef from an empty array),
  **`splice(@a, OFFSET, LENGTH, LIST)`** with its shorter forms.
- **A range**, `FROM .. TO`, in a list: whole numbers, each end cut
  toward zero, nothing if FROM is past TO.
- **A slice**, `@a[LIST]`, and of a list, `(LIST)[LIST]`: the
  elements at those indexes, as values.
- **`(LIST) x N`** in a list: the list N times (T101's refusal ends
  for `say`, and T143's for an argument).
- **`for my $x (LIST) { ... }`**, and spelled `foreach`: the block
  once for each value. `$x` is read-only (D17). `last` and `next`
  as in any loop.
- **`say LIST;`** and **`print LIST;`**: each value, one after
  another, nothing between.
- **An array in a call's arguments flattens**, so the count of
  arguments is known only as the program runs; the fault for a
  wrong count is step 8's.
- **In a sub**: its own arrays, new at each call, and the file's.
  `return @a`, a list-shaped last statement, and `@rest` in a
  signature are step 10's, and refused.

#### What perl does that the obvious build gets wrong

- **A `foreach` walks the array itself** (T5): a store to an element
  shows in the loop, a `push` makes it longer, a `shift` skips, a
  new list assigned to the array is walked. Through `(@a, @b)`, a
  slice, `? :`, a named element, and from inside a sub the loop
  calls. A range is fixed when the loop starts.
- **An element as an operand is the container** (T149): `$a[0] +
  chg()` has what `chg` stored; `$a[0] + shift(@a)` is 2 for an
  array that starts 1, 2; `$a[1] * splice(@a, 0, 1)` is 2, where
  reading late gives 3 and reading early gives 2 by luck; and one
  shape warns of a value that was freed. An array's count is a value
  at once: `@a + grow()` is the count before.
- **Flattened arguments are the elements** (T149): `f(@a)` whose
  `//=` default stores to `$a[1]` hands the second parameter the new
  one.
- **`@a || LIST` is the count** (T150): `my @f = @a || (9);` is
  one element, 3.
- **Where one value is wanted, a list-shaped thing is its last, its
  count, or nothing sensible** (T151, T68): `my $x = @a[0,1];` is
  the last; `my $s = splice(...)` the last removed; `my $n = (my
  ($p, $q) = @a);` the count of the right side; `my $x = (1..3);`
  is perl's flip-flop.
- **`pop @a + 1` doesn't compile** (T152), `pop @a || 0` does;
  `shift` alone, at the top level, shifts the program's arguments.
- **An index too large for a number wraps** (T153): `$a[1e30]` is
  defined, for an array of one.
- **A range of strings is another thing** (T154): `"a".."e"`,
  `"08".."11"`; an undef end warns.
- **`for my $x () { }` doesn't compile** (T155).
- **A `my @a` at the top level doesn't empty the array** (T156), as
  T134 has it for a scalar.

#### The questions

**Q1. An element as an operand.** A scalar variable is read when its
operator runs (D14), and the generated C does that by never copying
one. An element could be treated so, but perl's own answer stops
being a rule once the array can change size under it (T149): what it
gives turns on which of its internal values was freed.
(a) **Recommended: an element is read where it stands, a value, and
an expression is refused when a later part of it can change that
array**: store to an element of it, resize it or assign it, by
itself or through a sub it calls, worked out over the whole program
as D69 is. "A later part" is the other operand, a later argument, a
default of the sub being called, a later piece of a row of dots. So
`$a[0] + $a[1]`, `$a[$i++] + $a[$i++]`, `$t[$i] = $t[$i - 1] +
$t[$i]` are as perl has them, and `$a[0] + chg()`, `f($a[0],
shift(@a))`, `f(@a)` with a default that stores to `@a` are refused,
with a message that says to take the element into a `my` first. An
assignment needs nothing new: its right side runs first, as now.
(b) An element is a place, read late like a variable, and the
runtime pins its array against a change of size until the operator
has run: a store is agreed with (`$a[0] + chg()` is 51), a resize
faults. More of perl kept, for a pin in the runtime and its release
on every way out.
(c) Read early and refuse nothing. `$a[0] + ($a[0] = 10)` is then
11 where perl has 20: WRONG.

**Q2. `for my $x ($p, $q)`**, a `foreach` over scalar variables
named in the list (T13): perl walks the variables, so `$p = 7` in
the block shows in `$x`. An array can be frozen; a scalar can't.
(a) **Recommended: the values are copied, and the loop is refused
when its block, or a sub the block calls, can assign a variable
named in its list.** The same walk again. The common loops, `for my
$x ($lo, $hi)` over things the block only reads, are in.
(b) Refuse a scalar variable named in the list always; `($p + 0,
$q + 0)` says a copy is meant.
(c) Leave it refused, as it is.

**Q3. A list assignment as a value.** `if ((my @r = f()))`, `my $n
= (my ($p, $q) = @a);`, `my $c = () = LIST;`: in perl it is the
count of the right side.
(a) **Recommended: a list assignment is a statement, and refused
anywhere else.** `my @r = f(); if (@r)` says it. The countof idiom
`() =` is rare outside golf.
(b) In, as the count. One more thing an assignment can be, and a
test of `if ((my @r = ...))` against D53.

**Q4. A sub that returns nothing, in a list** (D71). Step 8 made it
a fault "until step 10", having no lists. There are lists now, and
the answer is none of them: `my @c = none();` is empty, `(1, none(),
2)` is two values, `g(none())` calls `g` with nothing.
(a) **Recommended: agree now, and D71's fault ends.** A call in a
list gives its one value or none; the argument count is already
counted as the program runs. Step 10 widens "one or none" to any
number.
(b) Keep the fault until step 10.

**Q5. Two sub-steps.** This is the largest step so far: a new kind
of value in the collector, lists through every expression, a loop,
and two static rules.
(a) **Recommended: build it as 9a and 9b, each green and committed**:
9a is arrays, lists, elements, the builtins, list assignment, `say
LIST`, flattening and Q1; 9b is `foreach`, ranges walked without
being built, the freeze, and Q2. One proposal, one review, this one.
(b) One build.

**Nothing to choose, worth your eye.**

- **The freeze** (D17), as it will be: an array is frozen while a
  `foreach` is over a list that names it: the array, a slice or an
  element of it, through brackets, `? :` and `||`. A range, a call
  and any other value freeze nothing, so **`for my $i (0 .. $#a) {
  $a[$i] *= 2 }` is how an array is changed in a loop**. Frozen,
  it may be read by anyone, and any store to an element or change of
  its size, from the loop or from a sub, is a fault, `an array was
  changed while a foreach is over it`. It is a count (two loops over
  one array), and it is given back on every way out: the end,
  `last`, a `next` or `last` to an outer loop, a `return`.
- **What is refused where one value is wanted** (T151, T68): a
  slice, a range, a comma list, `splice`, a list assignment. An
  array there is its count, and `(LIST)[N]` with one index is that
  element.
- **`pop` and `shift` take their brackets**, `pop(@a)`, unless
  nothing follows the array but the end of the expression (T152);
  each names an array, always. `push` and `unshift` are written
  either way, and need a value to add. `splice` has brackets.
- **`scalar(@a)`**, of an array and nothing else.
- **Faults**: an index that is not a whole number by `substr`'s
  rule, undef, or too large to be one (T153); a store before the
  start; `splice` past the end (perl warns) or before the start; a
  range with a string or an undef for an end (T154), or an end
  outside the integers; an array of more than 2^31 elements.
  `out of memory` is as it was.
- **A range as a list is built**, so `my @a = (1 .. 1e9);` is a
  fault for memory; a `foreach` over one range counts and builds
  nothing.
- **A file's array** keeps its slot and is empty as the program
  starts; `my @a;` at the top level stores nothing (T156).
- **Later, and refused with a message**: a slice on the left of
  `=`; `$#a = N`; `exists` and `delete` on an element; `for my ($i,
  $x) (...)`; `for` with no `my`, and over `$_`; `each`, `keys` and
  `values` of an array; `wantarray`; `@a` in a string.
- **The collector** follows an array to its values. A collection
  now costs the live values and not only the slots, so under D64's
  stress a test that builds a large array says its own interval.
- **No reference to an array, and none to an element** (step 13):
  an array is its variable's, and assigning one copies it.
- **A value has no past, asked again**: through an element, a list,
  a slice, `push` and `pop`.

#### The build, once the questions are answered

- **The model first, red** (`t/models/list.py`, on step 8's): an
  array is a Python list in a place, a list a Python list of
  values, the freeze a count. `same` tests: every form above with
  each kind of value; indexes at and past each end; list assignment
  of every shape; each builtin at its edges (`splice` with every
  sign of offset and length); ranges; slices; flattening into calls
  with defaults; `foreach` over every kind of list, nested, left by
  `last`, `next` and `return`; counts in every scalar position; the
  file's arrays from subs; and the operators of steps 1 to 6 on
  values that came through an element. Fault tests, each at its
  edge and each ending under perl: every fault listed; every way a
  frozen array is changed, and that it is not frozen after each way
  out of the loop.
- **By hand**: the programs the language can now say (a sieve, a
  bubble sort, a stack and a queue, Pascal's triangle, a moving
  average); every refusal, with what perl does in its comment.
- **The runtime**: an array as a heap value with its own storage,
  counted against the cap; the mark through it, with no recursion to
  overflow C's stack (arrays hold no arrays yet, and the mark is
  written for when they do); a runtime function that builds a list
  opens a frame; the freeze count. Its own tests in C.
- **The compiler**: arrays and lists in the tree; the resolver's
  second namespace; context in the checker (where a list may stand
  and where one value must); the two walks, with D69's; a call
  handed a count and where each argument is, flattened or not.
- **Break it on purpose**: the mark not following an array; a list
  built in no slot; the freeze not counted, not given back on each
  way out, not looked at by each of the six things that change an
  array; an element copied late, or its index worked out after the
  right side; each walk skipping defaults, or subs; a range built
  for a `foreach`; an off-by-one at each end of every index.
- **gcc, clang, `make sanitize`**; every golden test under stress.
- **An adversarial review of this proposal**, started with it.
- Leave out: `map`, `grep`, `sort`, `join`, `reverse`, `$_`, list
  returns and slurpy parameters (10); hashes (12); references and
  arrays of arrays (13); `@a` in a string (16).

#### What the review found

A reader with the proposal and perl, before anything was built
(`briefs/step9-review/`: `FINDINGS.md`, 45 programs with perl's
output, and its harness for pasts). Each finding was run again by
the builder and is in `claims.py`; T157 to T168 are its traps. **The
proposal's rule was stated for elements and for `foreach`, and
perl's lists hold every container.** Its two tools were the right
ones; each had too short a list of shapes, and the proposal had no
order of evaluation written down, where three forms don't run left
to right. **The text above is as it was proposed. This is how it is
amended, as the builder's recommendation, and all of it is Stevan's
to answer with Q1 and Q2.**

- **Q1, widened: one walk, for everything a list or an expression
  names.** A scalar variable in a list is read when the list is used
  (T157), exactly as an operand is (D14) and an argument (D73). So:
  **a later part of an expression or a list may not change what an
  earlier part names**, where what is named is a scalar variable
  standing as an item of a list, an element, a slice, a whole array,
  or `$#a`; "change" is by itself or through a sub; and "a later
  part" is anything worked out after it, an index of an assignment's
  target included. Refused, with one message. What stays agreed with,
  because the generated C already keeps the place: a scalar variable
  as an operand and as an argument of a call.
- **The order, written down** (T158, T159, T163), and agreed with:
  `$a[I] = V` works out V's calls, then I, then reads V and stores;
  `$a[I] OP= V` and a step work out I, **make the target** (the
  array grows to hold it, or it is the fault for before the start:
  T160), then V, then read, work and store; a list assignment works
  out its right side, then every target's index, then stores; a list
  slice works out its indexes before its list. A right side that can
  change the size of its target's array is refused by the walk.
- **The freeze, widened** (T162): of **every array named anywhere in
  the `foreach`'s list**, whatever it stands in; and Q2's refusal of
  every scalar named anywhere in it. It costs only loops that were
  going to be WRONG.
- **Past the end, where perl makes the element** (T161): an element
  or a slice past either end in a `foreach`'s list, and a slice past
  either end in a call's arguments, is a fault.
- **A slice of an empty list is empty** in a list (T164), and undef
  where one value is wanted: agreed with.
- **More faults**: `splice`'s offset and length by the index's rule
  (T165); a `foreach` over one range whose end is below -2^63 + 513,
  where perl dies (T166).
- **More refusals** (T167, T168): `@a[one index]`; `defined` and
  `length` of an array; a comma after an assignment's right side,
  `my @a = 1, 2, 3;`; `[` after a call's own brackets; `$a[0][0]`;
  `my ($x, $x)`; an array among a list assignment's targets that is
  not the last; a list assignment as a sub's last statement has no
  value (D18); a comma list on the left of an `x` where one value is
  wanted.
- **Three sentences of the proposal that were wrong about perl**,
  put right here: "the right side is finished first" (its calls
  are; what it names is read at the store); "its index worked out
  after the right side" as a breakage (for `=` that is perl's
  order); and "`splice` past the end (perl warns)" (only with a
  length; the fault stands for both).
- **Holes in the test plan**, each a test now: a printing sub in
  every operand of every new form; every one of the 22 ways an array
  is changed, against the freeze, from the block and from a sub;
  the freeze given back through two loops; T156 for each shape of
  `my`; indexes at both edges of the integers; `1..3` with no blanks
  (today's lexer reads a number); `say` with an undef in its list.
- **What held**: an array's count in 29 positions; 60 ranges against
  the rule; 53 calls of `splice`; Q4(a) in 14 positions; T155, T156;
  about 25 list assignments whose right side names what the left
  changes; and **a value has no past through an array**: 443,205
  comparisons of perl with perl, through 23 routes, none different.
- **What the freeze costs**, for Stevan to know: perl prints what a
  copy would, and the language faults, for doubling in place by an
  index kept beside the loop (`$a[$i] = $x * 2; $i++;`), which is
  the common one; for `push` and then `last`; for `pop` on the last
  time round.

### 10. List operators, `$_`, list returns (done)

Referee: perl. Size: large.

**Proposed 2026-11-25, by Fable 5.2 (the size the line asks for),
and agreed the same day: Stevan took the recommendation on each
question, which are now D82 (Q1, with a note on the licence), D83
(Q2), D84 (Q3), D85 (Q4) and D86 (Q5). Its adversarial review
found six ways to be WRONG: "What the review found", at the end,
says what each is and how the proposal is amended (D87). The text
is kept as it was proposed.**

**10a is built** (2026-11-25, by Fable 5.2): list returns, D18's
fault, slurpy parameters, `join` and `reverse`. 10b and 10c are not.

- **The model first, red before any code** (`t/models/ret.py`, commit
  c62a15b), on `each.py`: 1000 to 1002, about 250 lines on which perl
  5.42 agreed with it the first time they were compared, and 38
  programs that fault once each, 1010 to 1047: every list shape
  after `return` and as a last statement, to every kind of place
  that wants one value.
- **A sub that gives a list is known as the program compiles**
  (`shapes.ts`, which the resolver, the checker and the code
  generator share): one with a list-shaped `return` or last
  statement, or one that hands on a call of such a sub, and so on
  until nothing is added. It decides one thing: whether a call's
  arguments are each handed over as a place, read late (D73), or
  built as one list, when a call among them may give more than one
  value. A sub that gives no list still gives a call one value or
  none.
- **The call grew one argument**: where the arguments are when they
  were built as a list, one after another, so that a slurpy
  parameter can take as many as there are. `rt_arguments` and its
  array of pointers of a fixed size are gone from that path.
- **D18's fault** is raised by the `return` itself, before anything
  of the list is worked out, and names the `return`'s line.
- **What the build found** (T193): `return 1, 2;` returns both, and
  is refused for want of brackets; `(5, 6, 7)[two()]` where one
  value is wanted is the slice's last when `two` gives a list, so a
  slice by a call that gives a list is refused there; a `sub f(@r,)`
  compiles in perl and is refused; and five refusals of step 9's
  became tests of what is now in (480 to 482, 990, 991).
- **Broken on purpose** (`briefs/step10a-mutations.py`): 51 of 56
  caught the first time. Three were holes, each a way of being
  list-shaped that no test reached (brackets and a comma round an
  array, a slice of an array by one bracketed index, the second arm
  of a `? :` alone), and 1072 to 1074 close them; one breakage was
  the builder's own mistake and changed nothing; and one nothing in
  the language can see: whether `join` reads its separator before or
  after its list is built, since D87 refuses a list that could change
  it.
- **The numbers**: 760 golden tests, 125 unit tests, 677
  statements about perl; green under gcc, clang, and UBSan with
  ASan, poison on and off.

**10b is built** (2026-11-25, by Fable 5.2): `$_`, `for (LIST)`, the
`for` modifier, `map` and `grep`. 10c, `sort`, is not.

- **The model first, red before any code** (`t/models/it.py`, commit
  3f0b540), on `ret.py`: 1100 to 1102, about 200 lines on which perl
  5.42 agreed with it the first time, and 45 programs that fault
  once each, 1110 to 1154: each binder and each way its array is
  changed, the freeze given back, every shape that names an array,
  past the end in each binder's list, D18 for a `map` and a `grep`.
- **T131 twice more, and perl's own crash** (T194): a `for` that
  pushes onto its array never ends under perl, and **perl 5.42
  itself dies of a segmentation fault** on a `grep` whose block
  shifts or assigns its array. The freeze makes each a fault here,
  and no test asks perl for them.
- **A binder is a `foreach`**: the two `for`s are the same node with
  `$_` for a variable, and the runtime gained nothing. `map` and
  `grep` are a `foreach` in the middle of a statement: the block's
  statements are generated where they stand, their temporaries
  numbered after those the statement has in use, and the block's
  value is the statement's own to work out, added to the list it is
  building. Nothing calls anything.
- **`$_` is a declaration of its binder's**, in the scope of its
  block, so that a sub can not see it, a binder inside another hides
  it, and a list is read outside it, all by the rule variables have.
- **What a statement declares is stored to as it begins**, and a
  `map` in it has slots while it runs: the resolver gives the
  declarations slots after the map's.
- **What the build found**: a block that ends in a `say` is worth
  `true`, as a sub is (D70); `my $_` is refused by perl too; a
  block's last statement had to take a word operator, for `$a <=> $b
  or $a cmp $b` at 10c; and **the scan that tells a `for` of three
  parts from one over a list counted the semicolons in a block**,
  so `for (map { my $t = $_; $t * 2 } @a)` was read as three
  parts: found by a breakage that nothing caught.
- **Broken on purpose** (`briefs/step10b-mutations.py`, the compiler
  alone): 37 of 41 caught the first time. One test did not test what
  it was written for (a fault after a block of several lines: the
  `map` had taken the faulting item into its own list); one was a
  hole, a `map` in the first part of a `for` after a `my`, which is
  where the slots above matter; one is caught by a test of step 5's
  the script had not been running; and one changed nothing a program
  can see, and is out of the list.
- **The numbers**: 847 golden tests, 127 unit tests, 681
  statements about perl; green under gcc, clang, and UBSan with
  ASan, poison on and off.

**10c is built** (2026-11-26, by Fable 5.2): `sort`. **Step 10 is
done.**

- **perl's merge twice, each held to perl before the language knew
  of it** (D82). `t/models/merge.py` is `dynprep` and
  `S_sortsv_flags_impl` of pp_sort.c as a Python generator, which
  yields the two it wants compared; `runtime/sort.c` is the same as
  a machine in C. For 4,200 lists (random, in order, reversed, runs
  each way for the pass that looks for them, few keys for the one
  that gallops) under four ways of comparing, one of them no order
  at all, each asks for exactly the pairs perl's `sort` hands a
  block, in perl's order. The Python agreed with perl the first time
  it ran; the C differed on one list in the thousand, and the fault
  was the test's (C's `%` is not perl's for a number below zero).
  The model breaks itself eight ways, each caught.
- **The generated code drives** (D83): `rt_sort_next` runs the merge
  as far as its next comparison and returns the two values; the
  block is generated where it stands, as a `map`'s is; its value
  goes to `rt_sort_answer`; and `rt_sort_next` takes up where it
  was. In C that is the merge with its variables in a struct and a
  `switch` on which comparison it stopped at, each one a `case` in
  the middle of the loops it is in. The runtime calls no generated
  code, and no frame of its own is on the C stack while a block
  runs. A sort in a sort's block is another machine; a fault in a
  block gives the machines' memory back.
- **The port is a file of its own**, `runtime/sort.c`, which says at
  its head where it came from and under what terms, for the day the
  repository has a licence (D82). rt.c includes it.
- **The model first, red** (`t/models/sort.py`, commit 487284f):
  1200, and 1201, which is the comparisons themselves, logged by the
  block, over lists that take every path of the merge; perl agreed
  with both the first time. 26 programs that fault once each, 1210
  to 1235. The compiler passed 27 of the 28 the first time it
  compiled them; the other was the model writing `sort (8 .. 12)`.
- **What the review asked for is in**: a `sort` names what its list
  names; an undef in an array sorted in place is a fault; D80's
  fault past the end holds in a `sort`'s list; a word or a scalar
  first after `sort` is refused; no brackets of its own; a lone
  value is looked at for the four blocks perl throws away.
- **Broken on purpose** (`briefs/step10c-mutations.py`): 40 of 40
  caught, fifteen of them breakages of the merge itself; one, the
  single value picked up into a long run, was caught only by the
  runtime's own test of the machine, so 1201 has three lists that
  take that path, and the golden tests catch it too.
- **The numbers**: 898 golden tests, 129 unit tests, 682
  statements about perl; green under gcc, clang, and UBSan with
  ASan, poison on and off.
- **What step 10 hands on**: `map EXPR, LIST` and the builtins that
  mean `$_` are cut (D85), and can be proposed again; `reverse` and
  `sort` where one value is wanted wait for the step that has
  strings to propose (16); a slice on the left of `=`, `$#a = N`,
  `exists` and `delete` of an element, `@a` in a string, are still
  out; `keys`, `values` and a hash in a list come at 12, where the
  freeze and D76's names meet hashes; and the licence of
  `runtime/sort.c` is to be settled with the repository's.
Everything here about perl was run under 5.42.0 and is in
`briefs/claims.py` (46 rows, `T173` to `T184-global`). Traps: T3,
T4, T6, T8, T10, T15 to T18, T20, T23, T29, T41, T54, T59, T61, and
T173 to T184, found writing this. The outline this replaces said:
`map`, `grep`, `sort` with and without a block, `join`, `reverse`,
`foreach` and postfix `for` over `$_`; slurpy parameters; `return` of
a list, and D18's fault, with void as the third context; and that
the step decides block or hash after `map` (D21), `sort`'s
comparator (D14), a string as a range's end (T41), `map EXPR, LIST`,
`my $a` and `my $b` (T61), and `last` out of a `map` block (T59).

#### The picture

Three things, each standing on the one before.

**1. A sub gives back a list.** Step 8 gave every call a flag with
perl's three contexts, and step 9 a list to put values in. So this
is small: where a list is wanted, a call adds every value its sub
returned, where step 9 had "one or none". `return LIST`, a list as a
sub's last statement, `@rest` in a signature, and D18's fault for a
list-shaped `return` that reaches a call wanting one value. `join`
and `reverse` come here, being the two list builtins that are only
functions.

**2. `$_`, and the constructs that bind it.** `for (LIST) { }`,
`STATEMENT for LIST;`, `map { } LIST` and `grep { } LIST` are each
step 9b's `foreach` under another spelling: the list copied once,
every array named in it frozen, D77's refusal, and a block that runs
once for each value with `$_` that value. The block is compiled where
it stands, as a loop's block is: **`map` is a loop that adds its
block's value to a list**, and `grep` one that adds `$_` when the
block is true. Nothing calls anything, and D68's question does not
come up for them.

**3. `sort`, which is not a loop.** Which two values are compared
next depends on how the last comparison came out, so the block can't
be laid out as a loop's body by the compiler alone: the sorting and
the block have to take turns. Q1 is what order perl's comparisons
come in and whether it shows; Q2 is who is in charge of the taking
of turns.

#### The language at step 10

- **`return LIST;`** and a list as a sub's last statement: to a call
  where a list is wanted, every value. **D18's fault**: a `return`
  (or a last statement) that is *list-shaped*, reached by a call
  that wants one value, faults: `f returned a list where one value
  is wanted`. List-shaped is by the tree, as D18 has it: an array, a
  comma list, a slice, a range, `(LIST) x N`, `splice`, `map`,
  `grep`, `sort`, `reverse`, and `? :` or `|| && //` with such an
  arm, whichever arm is taken. `return (7);` is one value, and
  `return ();` is `return;`. `return f();` hands its own context on.
  A void call faults for nothing.
- **`sub f($x, @rest)`**: a last parameter that takes every argument
  left, as a new array of copies; `@` alone takes and names nothing.
  No default, and nothing after it: perl compiles neither (T182).
- **`join(SEP, LIST)`**, with brackets or without: SEP is one value
  (an array there is its count, T182), each value of the list is
  made a string as `.` makes one, so undef faults.
- **`reverse LIST`**, where a list is wanted.
- **`for (LIST) { ... }`** and **`STATEMENT for LIST;`**: `foreach`
  with `$_` for its variable. The statement is what may stand before
  `if` today.
- **`map { ... } LIST`** and **`grep { ... } LIST`**. The block is
  statements, the last an expression with no modifier, which is its
  value: for `map` a list (any number of values, none too), for
  `grep` one value, tested for truth. A `my` in the block is new
  each time round. They take every value to the end of the list they
  stand in, as perl's list operators do: `(9, map { $_ * 2 } 1, 2)`.
- **`$_`** is read-only (D17), and is seen in the block or the
  statement of the construct that binds it and nowhere else: not in
  a sub that block calls (to perl it is one global variable, T180).
  A binder inside another hides the outer `$_`.
- **`sort LIST`**: by string, as `cmp` orders, and stable. **`sort
  { ... } LIST`**: `$a` and `$b` are the two values being compared,
  read-only, seen in the block alone; the block's value says which
  comes first.
- **Frozen while they run**: every array named anywhere in the list
  of a `for`, a `map`, a `grep` or a `sort`; and D77's refusal for a
  scalar named there that the block can change.

#### What perl does that the obvious build gets wrong

- **`sort`'s comparisons come in an order, and it shows** (T3, T173):
  for `(5,3,8,1,9,2,7)` perl compares `53 81 92 31 38 58 27 79 12 23
  37 75 78 89`, the same pairs every run, and another sequence when
  the block is `$b <=> $a`. A block that prints, counts or stores
  shows the order. So does one that is not a consistent order: `sort
  { 1 }` of 1 to 5 is `5 4 3 2 1`, `sort { -1 }` is `1 5 3 2 4`.
  **And the commonest block of all is not consistent at the edge**:
  D49 compares an Int with a Num as doubles, so 2^53 + 1 equals the
  Num 2^53, which equals the Int 2^53, which is less than 2^53 + 1;
  perl sorts those three one way, and another merge would sort them
  another.
- **The block's value is cut to a whole number and then to 32 bits**
  (T173): 0.5 is "equal", 4294967296 is "equal", 2147483648 is
  "less".
- **`return` in a `sort` block ends the comparison, and in a `map`
  block ends the sub** (T174).
- **A block or a hash?** (T175, T54) perl looks at the first thing
  after `{`: a string or a number or a capitalised word, and then a
  comma, and it is a hash and a syntax error; so is `{ }`. `map {
  "a", $_ }` and `map { 1, $_ }` do not compile; `map { $_, 1 }`,
  `map { 1.5, $_ }` and `map { -1, $_ }` do.
- **A block that ends in an `if`** gives the empty string where the
  test fails (T176); `grep { ($_, 0) }` takes the last and warns.
- **`map` and `grep` make an element that is not there, as `foreach`
  does; `sort`, `join` and `reverse` do not** (T177).
- **Where one value is wanted** (T178): `grep` and `map` are a
  count; `reverse` joins its arguments and reverses the characters;
  `sort` is undef, with a warning.
- **`sort` works on the array's own elements** (T179, T10): a store
  to the array in the block shows in the result, `$a++` rewrites the
  array, and a `push` in the block of `@a = sort { } @a` is lost.
- **`$_` is one global variable** (T180, T15): a sub called from the
  block sees it, and a sub called from a `sort` block sees `$a`.
  `$_ *= 2` in a `for`, a `map` or a `grep` rewrites the array.
  `map { length }`, `grep { defined }` and `say for` mean `$_`.
- **`push @a, 9 for @a;` never ends** (T181; T131's kind).
- **A list where one value is wanted, through a call** (T183, T16 to
  T18): `(4, 5, 6)` is 6, `reverse` the joined string, `map` a
  count, `splice` its last, `sort` undef, a range the flip-flop.
- **Context is syntax** (T183): the last statement of a `map` block
  is called for a list, of a `grep` or `sort` block for one value,
  `join`'s first argument for one value, and a `map` in a `return`
  is a list whatever the sub was called for.

#### The questions

**Q1. The order of `sort`'s comparisons.** perl's is fixed, and a
program can see it three ways: an effect in the block, a block that
is no consistent order, and a fault in the block (which pairs are
compared decides whether a division by zero is ever reached).
(a) **Recommended: perl's merge, ported.** It is `pp_sort.c`'s
`S_sortsv_flags_impl`: runs found first (`dynprep`), then merged,
about 450 lines of C. Every comparison is then the one perl makes,
in perl's order, so every block agrees, an inconsistent one too, and
the oracle is exact: a block that logs each pair it is given, run
under perl and here over some thousands of arrays (sorted, reversed,
runs of sixteen and more for the long-run path, many equal keys for
the galloping one). D14 named this choice, and Chalk made it.
**One thing for Stevan to say yes to**: that file is perl's, "under
the same terms as Perl itself", and a port of it into the runtime is
a derived work that is linked into every compiled program; the
repository has no licence file yet.
(b) A merge of the language's own, and the block held to what can't
show: refused if it or a sub it calls changes anything or prints,
and a fault... for what? The edge of `<=>` above is the ordinary
block on ordinary values. Every comparison of an Int of 2^53 or more
with a Num would have to fault inside a `sort`, and a block that is
not `KEY($a) OP KEY($b)` refused. More rules, and they buy only not
porting.

**Q2. Who is in charge: the sort, or the generated code?**
(a) **Recommended: the generated code.** The runtime's sort is made
so that it can stop and be taken up again: `rt_sort_next` runs the
merge as far as the next comparison and hands back the two values;
the generated C runs the block, inline, as it would a loop's, and
hands the answer to the next `rt_sort_next`. In C that is the ported
merge with its variables in a struct and each comparison a place it
can return from and come back to (a `switch` on where it was). The
runtime still never calls generated code, a `sort` block is laid out
like a `map` block, and nothing new sits on the C stack between the
program and its block: what D68 asked to be kept open for step 29
stays open. The cost: the port is less of a copy of perl's text, so
it leans on the logged comparisons to show it is the same.
(b) The runtime calls the block, as a C function handed its
caller's frame. The port stays close to perl's text. It is the first
call from the runtime into generated code, and it puts the runtime's
C frames between a program and what its block calls, which is the
shape that is hard to undo when a call stops being a C call.

**Q3. `grep` and `map` where one value is wanted.** `my $n = grep {
... } @a;` and `if (grep { $_ eq $x } @a)` are the count, in perl,
and everyday (T178).
(a) **Recommended: the count, for both, as perl has it.** It is
what an array is where one value is wanted, and costs a line.
`sort` and `reverse` there are refused: perl's `sort` is undef with
a warning, and its `reverse` is another function (of strings, for
the step that has strings to propose). A `return grep { ... } @a`
reached by a call for one value is still D18's fault.
(b) Refused, with step 9's lists: `my @m = grep ...; my $n = @m;`.

**Q4. `map EXPR, LIST`, and the builtins that mean `$_` when given
nothing.** perl has `map lc, @a`, `grep $_ > 1, @a`, `grep {
defined } @a`, `say for @a` (T180).
(a) **Recommended: neither. A block always, and `$_` always
written.** `map EXPR, LIST` is the form where perl's parser guesses
(`map ($_ * 2), (1, 2)` is a `map` of nothing, with a warning), and
a builtin with no argument is already refused for what perl reads
after it (T94). `grep { defined($_) } @a` says it.
(b) `map EXPR, LIST` too. (c) Both.

**Q5. One step or three?**
(a) **Recommended: three, each green and committed.** 10a: list
returns, D18's fault, slurpy parameters, `join`, `reverse`. 10b:
`$_`, the two `for`s, `map`, `grep`. 10c: `sort`.
(b) One.

#### What has nothing to choose

- **Refused in a `map`, `grep` or `sort` block**: `return` (T174:
  perl gives it two meanings), `last` and `next` to any loop (T59).
- **A block's first token** (T175, D21): refused when it is a string
  or a number or a word and a comma follows, and when the block is
  empty; perl compiles none of them as a block. No comma after the
  block.
- **A block that does not end in an expression** is refused (T176),
  as a sub that ends so has no value.
- **The block's value in a `sort`** is a whole number by the index's
  rule, a fraction cut toward zero as perl cuts it, and a fault
  outside 32 bits, where perl wraps (T173).
- **Past the end** (T177): D80's fault for an element or a slice in
  the list of a `for`, a `map` or a `grep`; not of a `sort`, a
  `join` or a `reverse`, where perl makes nothing.
- **`$a` and `$b`** are names in a `sort` block alone (T61, T10);
  `$_` in its binder alone. A sub can't see either.
- **`sort` with no list, `sort NAME LIST`, `sort $f LIST`** (T29),
  `wantarray`, a string as a range's end (T41: still the fault).
- **D76 goes through a block**: what a block changes is what its
  `map`, `grep` or `sort` changes, for the walk.

#### The build, once the questions are answered

- **10a.** The model first, on `list.py`: a call's values, the
  fault by shape and by context, slurpy parameters, `join`,
  `reverse`. The call convention grows by one case: to a list a sub
  hands back a list. Fault tests: every list shape, through every
  arm, to every kind of place that wants one value.
- **10b.** The model on `each.py`: the binders are `foreach` with a
  name. Fault tests: 9b's, again for each binder (every way of
  changing a frozen array, every shape that names one, every way
  out), and T131's rule for every one of them.
- **10c.** The merge twice: in the model, in Python, and in the
  runtime, in C, each held to perl by logged comparisons, and to
  each other. Unit tests in C for the machine itself: stopped and
  taken up at every comparison, a collection at each.
- Tests are numbered from 1000: 000 to 999 has two small gaps left.
- **Adversarial review before any of it is built**, as the rule has
  it. What I would ask it first: whether perl's numeric `sort`
  leaves the values it sorted with a past that shows (it turns
  strings to numbers in place); `$_` and `$a` reached in ways the
  lexical rule does not see; contexts D18's shapes miss.

#### What the review found

**Six ways to be WRONG, eleven shapes perl warns of or refuses, and
a dozen places the text left a builder to guess**
(`briefs/step10-review/`, with its programs and two harnesses; T185
to T192, 20 more rows of `claims.py`). None changes an answer to Q1
to Q5. One line covers the three largest: `grep`, `sort` and
`reverse` hand on the containers they were given, as a list does; a
`sort` with a block treats its list as `map` and `grep` do; and what
perl does for a `sort` turns on whether it could throw the block
away, which it does for `{ $a <=> $b }` and its three kin, the only
block this proposal had tried. The amendments, which D87 records:

- **`grep`, `sort` and `reverse` name what their list names** (T185,
  W1): for D76's walk, with a scalar counted as an item. `(reverse(@a),
  chg())` has what `chg` stored, in perl. `map` copies and names
  nothing.
- **`join`'s separator is the first item of its list**, for that
  walk (T186, W2): perl reads it when `join` runs.
- **An undef in an array sorted in place is a fault** (T187, W3).
  `@a = sort BLOCK @a` is done in place by perl, which drops every
  element that was never stored, and whether one was is a past of
  the array's that the language does not keep. In place is `@a = sort
  ... @a`, through brackets on either side; `reverse sort` and a
  `sort` into another array are not.
- **Past the end, in a `sort`'s list too** (T188, W4): D80's fault,
  whatever the block. The proposal's "not of a `sort`" was wrong.
- **A word first after `sort`** that is not one of perl's own words
  is refused (T189, W5 and W6): a sub's name, with its brackets too,
  is the comparator to perl, and `true` there is the string `true`.
  `sort +k(), 3` and a block say what was meant.
- **A `sort` of one value** with no block, or with one of the four
  blocks perl throws away, looks at that value as a comparison would
  (T190): perl turns every value to a number or a string before it
  sorts, and warns.
- **`map`, `grep` and `sort` take no brackets of their own**: `sort
  (@a), 9` warns (T190), `sort(k(), 3)` and `sort k(), 3` differ,
  and `[` after them does not compile. `join(...)` and `reverse(...)`
  are functions, with brackets or without.
- **`join`'s separator is made a string whatever the list holds**
  (T190): an undef there faults with nothing to join.
- **Under a `for` modifier**: not `last`, `next` or `return` (T191:
  `last for 1, 2;` leaves the modifier's own loop), and not a second
  modifier (T192). `for () { }` is refused, as T155.
- **A slurpy parameter is filled when its turn comes**, after every
  default, from where the arguments are (T191), as each parameter
  before it is.
- **A binder's list sees the `$_` outside it**; and `$_`, `$a` and
  `$b` are seen through a block that binds another of them (T191).
- **In a block**: `return` at any depth is refused; `last` and
  `next` are refused when their loop is outside the block, and fine
  for a loop inside it (T192). A `{` first is refused (T192: a hash,
  to perl). A block's last statement is a value: two joined by `or`
  or `and` too (`$a <=> $b or $a cmp $b`), and an assignment to a
  scalar; a list assignment has none (D78) and is refused there.
- **T111's refusal knows `$_`, `$a` and `$b`** (T192): `say $_ -1`
  is a file handle to perl. `$_[0]` is refused.
- **T143's refusals end**: `(LIST) x N` after `return`, as a last
  statement and in a `map` block is a list, and list-shaped for D18.
- **`map` and `grep` may be statements** (perl does not warn);
  `sort`, `reverse` and `join` alone are a statement that only has a
  value.
- **What stood**: the numeric past, which the proposal asked about
  first. 108,416 comparisons of perl with perl through 32 routes;
  1,106 differ, and the compiler already faults on every one. The
  blocks perl throws away decide as the block would, pair by pair:
  21,600 sorts, values on both sides of 2^53 among them. The order
  of comparisons is the same in place, into a copy and under
  `reverse`, over 3,000 arrays. Context is syntax, 75 calls; D18's
  shapes, 47 `return`s.

### 11a. Interpolation (done)

Referee: perl. Size: large.

**Proposed 2026-11-26, by Fable 5.2 (the size the line asks for),
and agreed the same day: Stevan took the recommendation on each
question, which are now D91 (Q1, as the review amended it), D92
(Q2), D93 (Q3) and D94 (Q4); D95 has the builder's defaults, for him
to confirm. Its adversarial review found one way to be WRONG, which
amends Q1(a): "What the review found", at the end. The text is kept
as it was proposed.** Pulled forward from step 16, to before the
census (D90).

**Built** (2026-11-26, by Fable 5.2).

- **The model first, red before any code** (`t/models/interp.py`,
  commit ca0c424), on `sort.py`: 1300 to 1302, about 2,100 lines
  on which perl 5.42 agreed with it the first time they were
  compared, once two mistakes in the cases were mended; and 37
  programs that fault once each, 1310 to 1346. One of the mistakes
  was T199 itself: a case wrote two colons after a name, and perl
  read another variable. 138 tests failed against the compiler as
  it was.
- **By hand**: 1303, perl's own answers for what the model does not
  write (a string made where it stands, the assignments perl keeps,
  what follows a name and is text); 1349, the largest index there
  is; and 101 refusals, 1350 to 1450, written from a table of the
  program, the place and the message
  (`briefs/step11a-refusals.py`), which asks the compiler nothing.
  610 is a test of what prints now, and 200 and 201 are refused for
  a variable that is not declared.
- **The lexer does nearly all of it**: a string with a variable in
  it is a token whose value is its pieces, each shape with its
  place, and every refusal that needs no declaration is raised at
  its character. The token is still a string to whatever asks what
  a token is. **The tree has one new node**, whose pieces are the
  nodes the language had; the resolver looks each variable up by
  the rule it has, and knows it is in a string for two things: an
  array there is not named by the list the string stands in, and
  what is not declared is told how a string reads a name. The
  checker's walks have nothing to learn: a node they do not know
  has no parts. It is no constant, its pieces are checked as a
  list's are, and D57's refusal looks for it on the right of `.=`.
  **The generated C** is `rt_concat` and `rt_join`: each piece
  joined on before the next is worked out. **The runtime gained
  nothing.**
- **The compiler passed every test of the model's and every refusal
  the first time it ran them.** What failed were four tests that
  were wrong: a place counted in a comment, a sub named for a word
  of perl's, a `my` where the language has none, a line perl
  itself warns of.
- **Held to the reviewer's model** (`briefs/step11a-review/
  compiler.py` and `classify.ts`, written after the build): over
  1,885,000 strings from the reviewer's generators, the compiler and
  the model both take 805,000, and the lexer's pieces are the
  model's for every one. The 2,951 the compiler alone takes are
  escapes the model does not carry, and each prints what perl
  prints. A sample of 4,000 from each set was compiled and run
  beside perl: the same, or a fault where perl warns. The 2,644 the
  compiler alone refuses are D95's: a blank after an index's minus,
  a slice by one index. With `::` after a name let through on
  purpose the driver finds four programs that run where perl warns.
- **What the build settled** (D95): past ASCII is refused after a
  bare name alone; a slice by one index as outside a string;
  `"$x->$y"` with the other arrows; of two faults in one string,
  the left one's. One test that was planned could not be written, a
  pragma's argument with a variable in it: the variable is not
  declared where a pragma may stand.
- **Broken on purpose** (`briefs/step11a-mutations.py`, the compiler
  alone): 62 of 66 caught the first time. Four were holes, each
  closed by a test: a blank after a brace alone (1449, 1450); the
  largest index itself (1349); a variable in single quotes (1303);
  and a resolver that never leaves a string, which shows only in an
  array named after a string in a loop's list (1345).
- **The numbers**: 1,041 golden tests, 131 unit tests, 737
  statements about perl; green under gcc, clang, and UBSan with
  ASan, poison on and off.
- **What step 11a hands on**: step 12 gives `"$h{key}"` its
  meaning, and step 13 the arrows, `"@{[ ... ]}"` and `"${\ ...}"`,
  each a refusal with its step in the message today; step 16 keeps
  `\U` and its kin, `qq` and heredocs; an expression as an index
  in a string is cut (D91) and can be proposed again. The census's
  probes can now be read past their first string.

Everything here about perl was run under 5.42.0 and is in
`briefs/claims.py` (50 rows, `T196` to `T210-brace`; about 420
programs were run to find them). Traps: T34, and T196 to T210, found
writing this. T9, T22 and T23, which the outline named, are step
16's and step 9's: none is about interpolation. The outline this
replaces said: a variable in a double-quoted string, `"$x"`, `"@a"`,
`"$a[0]"`, `"@a[0, 1]"`, `"${x}"`; and that the step decides which
shapes interpolate, what joins an array's values, an undef in a
string, how a string sits with D57's row of dots and D76's walk, and
where T34's refusal ends.

#### The picture

Two things, and the second is most of the work.

**1. What a string is worth.** perl makes one value of an
interpolated string, at the place where it stands: its text and its
variables joined left to right, each variable made a string as `.`
makes one, an array as `join(" ", @a)` makes one. That is all of
the meaning, and the runtime has both operations already. **A string
is a value**: perl compiles it as an operation of its own, which the
row of dots round it does not take in (T196), so it is simpler than
the concatenation it looks like. D57 and D76 have nothing to ask of
it from outside.

**2. Where a variable in a string ends.** This is the lexer's, and
it is where perl is strange: a `$` may have blanks and a new line
before its name (T200); `::` after a name makes it another variable,
in silence for `$#a::` (T199); a letter past ASCII goes on with the
name (T205); `[` after a name is always an element, and what stands
in the brackets is any expression at all, read as code, quotes and
comments too (T201, T202); `->[`, `{` and a second `[` are steps 12
and 13 (T203); and `@-`, `@_`, `$-`, `$(` and thirty more are
variables of perl's own that print something, or nothing, in silence
(T204). So the rule is written from the other side: **a `$` or an
`@` in a string begins one of a short list of shapes, written one
way, or the string is refused.**

What the census's probes use, counted roughly over the 8,811 files
the census will read (6,152 have a `$` or `@` in double quotes):
`$name` 4,915 times in 3,564 files and `@name` 2,385 times in 2,051;
an element by a literal index 175 times in 134 files, by a scalar 3
times, by `$#a` 4 times, by arithmetic twice in one file; a slice 22
times; `$#a` 13 times. What is not this step's: a hash element 524
times in 403 files (step 12), a dereference or an arrow in about
200 files (step 13), `$@`, `$!`, `$0` and their kin in 189, `@_` in 113,
`$main::x` in 93, `$1` in 53. With scalars, arrays and the simple
elements in, 5,061 of the 6,152 files have no string the language
refuses for its shape; every index perl allows would add two.

#### The language at step 11a

- **`"$x"`**: the scalar's value, made a string. The name is the
  longest perl would take, so `"$x_y"` is `$x_y`; **`"${x}"`** ends
  the name where the writer says, `"${x}_y"`. In a `for`, `map`,
  `grep` or `sort` block, `"$_"`, `"$a"` and `"$b"` are as they are
  outside a string.
- **`"@a"`** and **`"@{a}"`**: the array's values with one space
  between each two, as `join(" ", @a)`; nothing for an empty array.
- **`"$a[I]"`**: the element. `$x[` in a string is an element of
  `@x`, as it is to perl, whether or not there is a `$x`; without
  an `@x` it is refused, and the message says to write `${x}[` or
  `$x\[` if the scalar was meant.
- **`"@a[I, J]"`** and **`"@a[I .. J]"`**: the slice, joined with a
  space.
- **`"$#a"`** and **`"$#{a}"`**: the last index.
- **What I may be** is Q1.
- **Each piece is made a string as `.` makes one**: a number as it
  prints, a boolean `1` or the empty string, D36's fault for a whole
  Num from 10^15. **An undef is D48's fault**, `undef where a string
  is wanted`: a scalar, an element past the end, an undef among an
  array's values or a slice's (T208). An element or a slice in a
  string makes nothing.
- **A string is a value, worked out where it stands**, left to
  right. It is a Str whatever it holds: `"$t"` of a boolean is a
  string (T207), and `"$n"` is `$n . ""`.
- `\$` and `\@` are those characters, as before, and so `"$x\[0]"`,
  `"$x\::y"` and `"me\@example.com"` say what they look like.
- Still step 16's: `\U`, `\L`, `\Q` and `\E`, `qq`, heredocs.

#### What perl does that the obvious build gets wrong

- **A string is not the dots it looks like** (T196): `"$x-" . ($x =
  5)` is `3-5` where `$x . "-" . ($x = 5)` is `5-5`. A build that
  turned a string into a row of dots would be refused by D57 where
  perl has an answer, and one that let the row read `$x` late would
  be WRONG.
- **Inside the string it is a row of dots** (T197): `"$i $a[$i++]
  $i"` is `1 1 1`.
- **perl loses an assignment** (T198, which is T129 again): `$t .=
  ($u = "$x$z");` never assigns `$u`.
- **`"$x::y"` runs** (T199): `use strict` passes a name with a
  package in it. `"$#a::"` prints `-1` and says nothing.
- **Blanks after a `$`** (T200): `"a $ b"` is `$b`.
- **An index is code** (T202): `"$x[1_0]"` is element 10, `"$x['1']"`
  and `"$x[\"0\"]"` are elements, a comment and a new line may stand
  in the brackets, and an index of twenty nines is the last element.
- **perl's own variables** (T204): `"@-"`, `"@+"`, `"@_"`, `"@$"` and
  `"@1"` are arrays, empty and silent; `"a$-b"` is `a0b`.
- **A name goes on past ASCII** (T205): `"$xé"` is the variable
  `$xé`.
- **A one-index slice warns** in a string as outside one (T206).
- **A string in a loop's list is a copy** (T209): nothing of D17's
  aliasing reaches through it.
- **In a `sort` block `"$a[0]"` is `@a`'s element** (T210, T195).

#### The questions

**Q1. What may stand in the brackets of an element or a slice, in a
string?** To perl, any expression, read as code inside the string:
with quotes of its own if they are single or backslashed, with calls,
assignments, comments. Outside a string the language has all of
that; inside one it has to be found by the lexer, in the middle of a
string, and perl reads the pieces of the string late (T197), so an
index that changes a variable shows in the pieces before it.
(a) **Recommended: a whole number or a scalar variable.** `"$a[0]"`,
`"$a[-1]"`, `"$a[$i]"`; in a slice, two or more of those with commas
between, or a range between two of them: `"@a[0, 1]"`, `"@a[$i ..
$j]"`, `"@a[0, 2 .. 4]"`. The number is decimal digits with a minus
or without, the whole index is on one line, and blanks are allowed
where perl allows them. Anything else is refused, and the message
says to take the index into a `my` first. Then nothing in a string
can change anything, the order its pieces are read in can not show,
and D57 and D76 have nothing to check inside one. It is what 178 of
the probes' 184 elements in strings are (four of the others are
`$a[$#a]`, and two `$i+1` and `$i-1`, in one file).
(b) An expression that changes nothing: arithmetic on numbers,
scalars, `$#a` and other elements, no assignment, no step, no call,
no quote. `"$a[$i + 1]"`, `"$a[$#a]"`, `"$a[$i[0]]"`. The lexer
reads an expression inside a string, by its own rules run again on
those characters, and each difference between how perl reads code in
a string and outside one is a place to be wrong. It adds those six
of the probes' elements.
(c) Whatever perl takes that the language has, with D57's and D76's
walks through the string's pieces. Calls in an index, and the
refusals that go with them.

**Q2. A `$` or an `@` that perl takes for text.** `"a @ b"`, `"a@"`,
`"@@"`, `"me@.x"` are text to perl, in silence; `"$x->y"`, `"$x->"`,
`"$x:"`, `"$x-1"`, `"$x.$y"`, `"$x's"` are a variable and then text.
(a) **Recommended: what follows a shape is text, as perl has it; a
`$` or `@` that begins no shape is still refused.** The second half
is T34 as it stands, with a shorter list of what it stops. `"a @
b"` would be harmless, but the rule "an `@` in double quotes is an
array's, or has its backslash" is one line, and perl's rule for
which `@` is text is a table (`@-`, `@+`, `@_`, `@$` and `@1` are
not, T204). For what follows a shape there is no table: after a
name, an element, a slice or `$#a`, the language refuses `::`, `{`,
`[` (after a name it is the element or the slice), `->` before `[`,
`{`, `@` or `$`, and a character past ASCII; after `${x}` and
`@{a}` nothing (T201, T203). Everything else is text.
(b) Text wherever perl is silent: `"a @ b"` and its kin are in. The
lexer carries perl's table.
(c) Stricter after a shape: refuse any `->`, any `:`, any `'` hard
after a name, so that `"$x's"` and `"$x: $y"` want braces. Safe, and
it would refuse what everyone writes.

**Q3. `$#a` in a string.** perl interpolates it, and 13 probes use
it.
(a) **Recommended: in**, `"$#a"` and `"$#{a}"`, since perl has one
reading of them and it is a line of the lexer. `::`, `[` and `{`
after it are refused (T199, T203).
(b) Refused: `"last: " . $#a` says it.

**Q4. The tests written round its absence.** Steps 5 to 10 wrote
`say $x . " " . $y;` and `say join(" ", @a);` where anyone would
write `"$x $y"` and `"@a"`.
(a) **Recommended: leave them.** They test what they were written to
test, their models are records of their steps, and rewriting 800
tests proves nothing. New tests and new models use interpolation
from here, and the refusal tests of T34 that are now in the language
become tests of what they print (as five of step 9's refusals did at
10a).
(b) Rewrite the models to print through strings.

#### What has nothing to choose

- **`$"`** is not in the language, so the space between an array's
  values is always one space, as perl's is until it is set.
- **An undef is a fault** (D48, D15: perl warns), everywhere in a
  string.
- **D57 and D76** (T196, T209): a string is a value, so it is no
  piece of the row it stands in, names nothing for D76's walk,
  freezes no array in a loop's list, and names no scalar for D77.
  Inside it, with Q1 as recommended, nothing can change. One refusal
  is added to D57, perl's fault and not the language's: **the right
  side of `.=` may not be an assignment of an interpolated string**
  (T198), unless the string is one variable, one array or one
  element and nothing else, where perl does assign.
- **A `$` or `@` is hard against its name or its brace** (T200), and
  a name in braces is hard against both: `"${ x }"` is refused, and
  so are `"${x[1]}"` and `"@{a[0,1]}"`, which perl warns of (T201).
- **`"${\ ...}"` and `"@{[ ... ]}"`** are refused, with a message
  that says they come with references (step 13). So are `"$$x"`,
  `"@$x"` and `"${$x}"`.
- **`"$x{...}"` and `"@a{...}"`** are refused until step 12, with a
  message that says so and says how to write a brace as text.
- **A slice by one index** is refused, as outside a string (T206).
  `"@a[@which]"`, a slice by an array, is refused with Q1 as
  recommended.
- **A variable that is not declared** is refused as it is anywhere,
  and the message shows the name that was read: `"$x_y"` with only
  `$x` declared says `$x_y`, and how to write `${x}_y`. For
  `"user@example.com"` it says `@example`, and `\@`.
- **A character past ASCII hard after a name** is refused (T205):
  perl's rule is every letter, digit and mark of Unicode, by perl's
  tables, and `${x}` says what is meant in a way no table has to
  agree on. It refuses `"$x→"` too, which perl takes.
- **`$_[`** is refused: an element of `@_`, which the language does
  not have (T210). `"$a[0]"` in a `sort` block is the array's
  element, as it is outside a string (T195).
- **T175 stands**: a `map` block that begins with a string and a
  comma is refused whether or not the string interpolates.
- **A string that interpolates is no constant**: `if ($x = "a$y")`
  is not D53's refusal, and perl does not warn of it.
- **The lexer finds the end of the string first**, as perl does: the
  first `"` without a backslash, whatever brackets are open.

#### The build, once the questions are answered

- **One step.** It is the lexer, a node, a walk or two that learn to
  stop at it, and a few lines of generated C.
- **The lexer** turns a string with a variable in it into a token
  whose value is a row of pieces: text, and for each variable its
  shape, its name, its index if it has one and its position. Every
  refusal above is raised there, at the character, but the ones that
  need a declaration.
- **The tree**: one new node, an interpolated string, whose pieces
  are text and the nodes the language has already (`var`, `elem`,
  `array`, `slice`, `lastindex`), so the resolver finds each
  variable by the rule it has. The checker's walks for D57, D69, D76
  and D77, the freeze and D80's fault past the end treat it as a
  value and do not look inside.
- **The generated C** is what `.` and `join` generate: each piece
  into a temporary, left to right, an array through `rt_join` with a
  constant space, and the pieces joined with `rt_concat`. **The
  runtime gains nothing**, unless joining many pieces one at a time
  is slow enough to want one call that takes them all; that would be
  measured first, and it would be the runtime's first function of
  many operands, which opens a frame.
- **The model first, red before any code** (`t/models/interp.py`, on
  `list.py`'s values): each shape, each kind of value in each shape
  (Int, Num, the Num that faults, boolean, Str, undef), text and
  escapes between, a string as every kind of operand. A program for
  each fault, one fault each: undef in each shape, past each end,
  D36's Num, an index that is no whole number.
- **By hand**: T196's and T209's programs with perl's answers, since
  what they test is that nothing is read late and nothing aliased;
  and a refusal test for every shape this proposal refuses, with the
  character each message points at.
- **T34's old tests**: the ones whose shape is now in become `same`
  tests.
- **Broken on purpose**, as every step: the lexer's ends of names,
  the order of the pieces, the space, each fault.
- **`docs/LANGUAGE.md`**, "Writing strings", gains the section; D43's
  line that a `$` must have its backslash goes.
- Tests are numbered from 1300.
- **Adversarial review before any of it is built.** What I would ask
  it first: a string perl reads as some other variable than the
  lexer's rule does (the end of a name is the whole risk); a place
  where an interpolated string is not the value this says it is (the
  optimiser: T198 was found by trying, not by rule); and whether
  `"$x"` and `$x . ""` ever differ in what a later operation sees.

#### What the review found

**One way to be WRONG, one shape perl refuses, one place the text
left a builder to guess, and no recommendation overturned**
(`briefs/step11a-review/`, with the reviewer's model of the lexing
rule, its programs and seven scripts; T211 and T212, five more rows
of `claims.py`). The amendments:

- **The number in an index is the language's own whole-number
  literal** (T211): `0`, or digits that do not begin with a zero, a
  minus before it or not, and no more than 2^63 - 1. Q1(a) said
  "decimal digits", and to perl `"$a[010]"` is element 8, in
  silence; `"$a[08]"` does not compile; and from 2^63 up an index
  wraps to the other end of the array, in silence. Outside a string
  the language refuses all three already.
- **T198's refusal has no exception for a long string** (T212):
  T129 found that perl keeps the assignment of a concatenation of
  three pieces; of a string it loses every one of two pieces or
  more. And it loses it behind a test perl folds, so the refusal
  looks through what D57's looks through.
- **For the build**: five places in the compiler ask whether a token
  or a node is a string (what comes after a value, T175, what
  follows a bare `undef`, the index of a string known as it
  compiles, a pragma's arguments), and three more walks meet an
  array or a slice inside one (what is list-shaped, an array as a
  count, how a call's arguments are handed over). Each has to learn
  that an interpolated string is one value. `say "$x" -1;` is 2, and
  `return "@a"` is one value.
- **Left open, either reading safe**: a blank after an index's minus
  (refused, as the simpler); a comma after a slice's last index
  (allowed, as a list's is); `...` for `..` (refused).
- **What stood**: where a variable ends, over about 890,000 strings
  the reviewer's model accepts, each run under perl and held to the
  same output with nothing on stderr; index and slice bodies, 2,469
  accepted once amended; every word perl has a meaning for, as a
  name in a string, 299 of them in 21 places; a string as a value
  made where it stands, 80,000 programs; `"$x"` against `$x . ""`,
  69 kinds of value under 18 things a later operation can see; and
  that an interpolated string where a plain one stood does not
  change how perl reads the statement, 7,285 strings in the 136
  `same` tests. `.=` is the only place perl loses the assignment,
  of 111 shapes tried.
- **What it did not cover**: Q1(b) and Q1(c) were not modelled;
  characters past ASCII were tried by hand; no loops or blocks in
  the generated programs; which line a fault in a string of several
  lines names.

### 11b. The census (done)

Referee: perl. Size: medium.

**Proposed 2026-11-26, by Fable 5.2, and agreed the same day: what
Stevan had said already is under "Decided" and is D96, and he took
the recommendation on Q1 to Q4, which are D97.** After 11a (D90).
D11; perigrin has agreed.

**Built** (2026-11-26, by Fable 5.2).

- **The import** (`t/census/import.py`, which needs the three
  repositories beside this one, and is run again when one moves):
  5,786 probes from 9,059 programs, `use v5.42;` in front of each
  that lacked it, a copy counted once; `SOURCES.tsv` has every
  place each came from, each repository's revision and its licence.
  206 that perl itself stops at went to `not-perl/`.
- **The census** (`t/census.py`, `make census`, about two minutes):
  the compiler's front over every probe in one process
  (`t/census/front.ts`), since most are refused; the driver, a run
  with the knobs every test has, and perl under eight seeds, for
  the ones that pass. `--sort` moved the 2,633 refused by design to
  `by-design/`, each with its decision in `BY-DESIGN.tsv`: 1,721 for
  D17 (`@_`, a sub with no signature, a loop's variable changed),
  453 for D19 (`our`, `local`, `package`), 119 for D13, 81 for D76,
  74 for D92.
- **The first census** (`t/census/census.json`): **2,947 probes
  run: 718 SAME, 66 LOUD, 2,163 REFUSED, no WARNS, none UNJUDGED,
  no WRONG.** Of the refused, 1,662 wait for a step (643 for
  references, 638 for hashes, 214 for patterns, 97 for step 16),
  and 501 are *open*: 85 kinds of message the table has no reason
  for, the largest a `$` or `@` that begins no name (202: perl's
  own variables and dereferences without braces) and an assignment
  to what is no variable (96). Of the LOUD, 28 are an array changed
  while a loop is over it, 12 an integer overflow, 10 a string that
  is no number.
- **What it found before it was written**: T213, eleven probes
  WRONG, one trap of step 9's, fixed first (see the Status).
- **The check** (`t/checks.py census`, in `make test`): runs no
  probe; holds the file to the probes of `run/`, to its own counts,
  to no WRONG, and to the last commit's SAME; and runs the census's
  own tests, 33 of them: the judge on each kind of run, the
  reasons, and the check itself against each thing it guards
  (`t/census.py --self`). With a SAME probe's verdict changed by
  hand in the file, `make checks` fails and names the probe.
- **What 11b hands on**: every step's account says how the census
  moved; a step that takes a construct in takes its row out of the
  census's table of reasons; the 501 open refusals are to be read,
  and each given a reason or found to be a refusal the language
  should not make; PerlOnJava's suite at step 18.

#### What was measured first

Every probe was run once beside perl 5.42 by a throwaway script,
`use v5.42;` put in front of each that lacked it (all but 21).

- **The probes**: perl5-son's `t/corpus/probes` (1,053) and its
  audit's (4,557), Chalk's `t/data/audit-probes` (3,179, all but 18
  of them copies of the audit's), and pvm's `conformance/mdtest`
  (270 programs, 267 with perl's output): **5,786 distinct
  programs**, 820 KB.
- **Under perl, with the line in front**: 5,493 run clean, 87 warn,
  69 die, 137 do not compile (most for `use strict`).
- **Here**: 4,990 refused, 718 the same as perl, 67 a fault where
  perl prints on, and **11 WRONG**, which is why the census exists.
  The eleven were one trap of step 9's (T213), fixed the same day
  and before this was written.
- **What refuses them**, by the first refusal met: about 2,200 an
  operator or a word that comes with a later step; 1,240 `@_` or
  `$_[0]`; 700 a sub with no signature; 340 a variable of perl's
  own; 340 `$_` or a loop's variable changed. So a large share is
  refused by design (D17, D18, D21) and always will be.
- **Not probes**: PerlOnJava's unit tests in pvm (986 files, each a
  `Test::More` script: step 18, when a module can load, and then a
  second measure of another kind); pvm's parser fragments, which
  print nothing.

#### Decided

- **`use v5.42;` is put in front** of a probe that lacks it (Stevan,
  2026-11-26). The language has no other first line, and perl's
  output is regenerated here from the file as imported.
- **The probes are imported into `t/census/`**, pvm's mdtest
  programs with them, perl's output regenerated (Stevan).
- **A probe refused by design is kept and not run**; if the
  language takes back what refuses it, the probe moves to where it
  is run (Stevan).
- **`make census` writes a JSON file of the results, kept in git**:
  the WRONG ones can be found and put in order, and the file's
  history is the progress (Stevan).

#### The proposal

- **`t/census/run/`**: the probes that are compiled and run.
  **`t/census/by-design/`**: the ones the language refuses for good,
  each beside the decision that refuses it. **`t/census/not-perl/`**:
  the 206 perl itself stops at with the line in front (does not
  compile, or dies), kept for the record and never run. One file a
  program, named for where it came from; a program that came from
  two places is one file, and `t/census/SOURCES.tsv` lists every
  place, with each repository's revision and licence.
- **`t/census/census.json`**, written by `make census` and by
  nothing else: for each probe in `run/`, its verdict, and for a
  refusal its message, for a fault its message and line; sorted by
  name, one probe a line, so that a diff reads; and the counts.
- **The verdicts** are D11's four, and two more: **WARNS**, perl
  warns and the language prints the same (D15 says that is no
  agreement, and it is no WRONG either: a place to look); and
  **REFUSED** carries a reason, *later* with the step that will take
  it or *open* when nobody has said.
- **`make test` checks the file, and runs no probe**: it is the
  compiler's own record, so the check is that it is there, that it
  lists exactly the files of `run/`, and the ratchet: no WRONG, and
  no probe that was SAME in the last commit is anything else now.
  `make census` is apart, and takes some minutes.
- **The oracle's rules hold for probes**: eight seeds, and a probe
  whose output moves with the seed is judged on none of them (its
  verdict says so); T131's cap on what a program prints, and a
  limit on its time; perl run plain.
- **Every WRONG becomes a golden test and a row of `TRAPS.md`** when
  it is fixed, as T213 has.

#### The questions

**Q1. How is "refused by design" told from "refused for now"?**
(a) **Recommended: a table in the census's script, from a refusal's
message to its reason**: a decision's number (by design), a step's
number (later), and anything the table does not know is *open*, and
`make census` lists those to be read. The compiler's messages do not
change, and the table is a hundred lines that says what the language
has decided about Perl. A probe is moved to `by-design/` by `make
census --sort`, never by hand.
(b) Each refusal in the compiler carries its reason, a field on the
diagnostic. Exact, and it touches every `refuse` there is (about
210).
(c) By hand, a probe at a time.

**Q2. May a WRONG stand in the committed file?** D11 says WRONG is 0
and each is fixed before the next step.
(a) **Recommended: yes, while it is being worked on, and never at
the end of a step.** `make census` writes what it finds; a WRONG in
the file fails `make test`, loudly, with the probe's name; so the
commit that finds one is red and the one that fixes it is green, and
the history has both. A list to put in order is the file itself,
filtered.
(b) No: `make census` refuses to write a file with a WRONG in it.
Then the finding is in nobody's history.
(c) Yes, with a field that says a WRONG is known and when it is due,
which `make test` allows. That is the door D11 shut.

**Q3. A probe that is only the first refusal deep.** A program with
`@_` on line 1 and a hash on line 3 is refused for `@_`, and that
is by design; the same program with the lines the other way round is
refused "for now". The census sees one refusal a program.
(a) **Recommended: live with it, and say so.** A probe's reason is
its first refusal's; as steps land, probes move from *later* to the
next thing that stops them, and some arrive at `by-design/` late.
The counts are honest about what the compiler said.
(b) Make the compiler go on after a refusal, to collect them all.
Machinery, and a second refusal after a first is often nonsense.

**Q4. One step, and what it leaves.**
(a) **Recommended: one.** The import and `SOURCES.tsv`; the script
and its own tests (a probe of each verdict, written for it, and the
ratchet broken on purpose); the first `census.json`; the check in
`t/checks.py`; `docs/` and the Status. PerlOnJava's suite is named
at step 18.
(b) Two: the import first.

### 12. Hashes (done)

Referee: perl. Size: medium.

**Proposed 2026-11-26, by Fable 5.2, and agreed the same day:
Stevan took the recommendation on each question, which are D98
(Q1), D99 (Q2), D100 (Q3) and D101 (Q4). Its adversarial review
found two ways to be WRONG: "What the review found", at the end,
and D102, the builder's defaults on it, for him to confirm. The
text is kept as it was proposed. 12a and 12b are built ("12a, as built" and
"12b, as built", at the end): the step is done.** D27 (a hash keeps the order its keys were first stored
in) and D17 (what freezes) are decided already, and this stands on
them.

Everything here about perl was run under 5.42.0 and is in
`briefs/claims.py` (26 rows, `T214` to `T222`). Traps: T2, T7, T63,
and T214 to T222, found writing this. The outline this replaces
said: literals, elements, `exists`, `delete`, `keys`, `values`, a
hash in list and scalar position, slurpy `%opts`, slices; a hash
frozen while `values`, a slice or the hash itself is iterated, and
not while its `keys` are; a `same` test sorts its keys; `=>` quotes
the word on its left, whatever the word.

**The census**: 638 probes wait for this step, more than for any
other. Of them 536 use `=>`, 466 declare a hash, 442 read an
element, 184 use `keys` (100 of those sorted), 55 `exists`, 52
`delete`, 30 `values`, 29 a slice, 10 `each`. But 205 also want a
reference and 276 a hash's element in a string, so the step's own
account will say how many came through.

#### The picture

**A hash is an array whose indexes are strings.** Nearly every rule
is step 9's with "key" for "index": an element is read where it
stands and a read makes nothing (T216); storing makes the key; the
orders of an assignment are the same (T218); D76 and the freeze say
the same things of the same shapes (T217). What is new is small:
keys are strings, and there are three ways to write one; `exists`
and `delete`; `keys` and `values`; and the order, which perl does
not have and D27 gives.

#### The language at step 12

- **`my %h;`** and **`my %h = LIST;`**: a hash of its own name (`%h`,
  `@h` and `$h` are three variables). The list is keys and values
  by turns; a key given twice keeps its last value and its first
  place; **an odd number of values is a fault** (T219).
- **`=>`** is a comma that makes a string of the word before it,
  whatever the word: `(if => 1, true => 2)` has the keys `if` and
  `true` (T214).
- **`$h{KEY}`**: the element. **One word alone in the braces is that
  string**, `$h{name}`, whatever the word; anything else is an
  expression, made a string as `.` makes one: `$h{$k}`, `$h{"a
  b"}`, `$h{$i + 1}`, `$h{1}` (T215). An undef key is D48's fault.
  Reading a key that is not there gives undef and makes nothing;
  storing makes it; `$h{k}++`, `+=`, `.=`, `//=` and the rest work
  on it as on an array's element.
- **`exists $h{k}`**, **`delete $h{k}`** (which gives the value that
  was there, or undef), with brackets or without.
- **`keys %h`**, **`values %h`**: lists, in the hash's order; where
  one value is wanted, the count.
- **`%h` where a list is wanted** is its keys and values by turns;
  **where one value is wanted, how many keys** (T219): `if (%h)`,
  `my $n = %h`.
- **`@h{K1, K2}`**: a slice, the values at those keys, undef for one
  that is not there.
- **`sub f($x, %opts)`**: a last parameter that takes what is left
  as a hash; an odd number left is a fault, as it kills perl
  (T219). `%` alone takes and names nothing.
- **The order** (D27): `keys`, `values` and the hash in a list go
  in the order the keys were first stored; a key deleted and stored
  again is last. perl's order is another every run, so a test that
  shows it sorts, and the oracle check refuses one that does not.
- **`"$h{k}"` in a string**: Q2.

#### What perl does that the obvious build gets wrong

- **`$h{true}` is the key `true`**, and so is `(true => 1)`; `$h{q}`,
  `$h{shift}` and `$h{time}` are those words (T214, T215). A build
  that asked its table of names first would be WRONG for every one.
- **A sub's name before `=>` is not called** (T214): `(f => 2)` is
  the key `f` beside a sub `f`.
- **`=>` quotes across the end of a line and a comment** (T214).
- **A key is a string, so `1`, `1.0` and `"1"` are one key**, and
  `010` is the key `8` (T63, T214).
- **`exists $h{a} + 1` dies** (T220): the sum is the argument.
- **`&&=` makes the key and stores nothing** (T216).
- **A key that is not there is made** by a loop over it, by `map`,
  `grep` and `sort`, and by a slice among a call's arguments
  (T216), as an array's element is.
- **`values` are the hash's own** (T217, T218): a store shows
  through a loop over them, and through a list they were put in.
  `keys` are copies.
- **A `%` parameter with an odd number of arguments is fatal in
  perl** (T219), where an odd assignment only warns.

#### The questions

**Q1. One step or two?**
(a) **Recommended: two, each green and committed.** 12a: the hash
itself (declaring, the literal and `=>`, elements, `exists`,
`delete`, `keys`, `values`, the count, assignment and copying, D76
and the orders), which needs the runtime's table. 12b: what stands
on it (the freeze in loops and binders, slices, `%opts`, a hash's
element in a string).
(b) One.

**Q2. A key in a string.** `"$h{name}"` is in 276 of the waiting
probes. To perl what stands in the braces is code, as an index is
(D91 met the same thing): quotes, calls, arithmetic.
(a) **Recommended: a word or a scalar variable**: `"$h{name}"`,
`"$h{$k}"`, and nothing else; the message says to take the key
into a `my`. Of the probes' keys in strings 304 are a word or a
variable, 10 a number and 3 a quoted string. A slice in a string,
`"@h{...}"`, is refused: a list of keys there has to be quoted, and
a string cannot hold the quotes without backslashes.
(b) And a whole number, and a string in single quotes: `"$h{1}"`,
`"$h{'a b'}"`. Thirteen more of the probes' keys; and a number
brings the leading zero back (T221: `"$h{01}"` is the key `1`).
(c) Whatever perl takes.

**Q3. Slices on the left of `=`, and `%h{...}`.** `@h{"a", "b"} =
(1, 2);` stores two keys. An array's slice on the left is still out
(step 9 left it).
(a) **Recommended: both in at this step, the array's and the
hash's**, as targets of a list assignment: it is one rule for the
two, D80's order is already written for it (the right side, every
index or key, then the stores), and 29 of the waiting probes use a
hash's slice. `%h{...}`, the slice that gives keys and values, is
cut: four probes, and perl warns of it where one value is wanted.
(b) Reading only, as arrays have it; the left side later.

**Q4. `each`, and `foreach my ($k, $v) (%h)`.** `each` is cut
already (its iterator is hidden state in the hash). The loop of two
variables is perl 5.36's replacement, and `SURFACE.md` has it for
this step.
(a) **Recommended: neither, at this step.** `for my $k (sort keys
%h)` says it, and is what a test has to write anyway, since the
order of the other is perl's own. A loop of two variables is a
second shape of `foreach` in every pass, and can be proposed when a
program wants it.
(b) The loop of two variables, over any list, freezing as a loop
over `%h` does.

#### What has nothing to choose

- **D76 for a hash** (T218): an element, a slice, the hash in a
  list and `values` name their hash, and a later part may not
  change it; `keys` names nothing. An assignment to an element and
  a `++` before one name it too (T213).
- **The freeze** (D17, T217): while a `foreach`, a `map`, a `grep`
  or a `sort` runs, a hash named in its list by `values`, by
  itself, by a slice or by an element is frozen; a store to it, a
  delete or a new key is the fault arrays have. Not by `keys`.
- **A key that is not there**, in such a list or in a slice among a
  call's arguments, is D80's fault (T216).
- **The orders are an array's** (T218): `$h{K} = V` is V, then K,
  then the store; `$h{K} OP= V` is K, the element made, then V.
- **`exists` and `delete` before an operator that binds tighter**
  are refused without brackets (T220); `delete` of a slice gives a
  list; `exists` and `delete` of an array's element stay out.
- **Refused**: `-word` as a key (cut already); a word with `::`;
  `$h{}`; `%h` in a string is text, as it is to perl; `"$h{a}{b}"`
  and `$h{a}{b}` (step 13); `undef %h`, `keys %h = N`, `%$r`,
  `wantarray`, `local`; `scalar(%h)` is allowed, being the count.
- **Where one value is wanted**: `%h`, `keys %h` and `values %h`
  are a count; a slice is refused, as an array's is.
- **A `same` test sorts** what it prints of a hash's order, and
  `t/checks.py` refuses one that does not. The check's reading rule
  is by pattern (`TRAPS.md`, "The checks themselves"), and this is
  the first step to lean on it: it is reviewed again once the
  step's tests exist.
- **In the runtime** a hash is a block of the collector's with
  storage of its own, as an array is: its entries in the order
  they were stored, and an index over them by the key's bytes. A
  delete leaves a hole that the next growth closes. No seed: the
  order is the language's, and a table that an adversary can slow
  down is a question for the step that reads input (21).

#### The build, once the questions are answered

- **12a.** The model first, on `list.py`'s values: a Python dict is
  already a hash that keeps the order of first storing. Fault
  tests: an odd list, an undef key, D36's Num as a key. The
  runtime's table, with its own tests in C. The census's table of
  reasons loses its rows for step 12.
- **12b.** The model on `each.py` and `it.py`: every way of
  changing a frozen hash, for each binder and each shape that names
  one; a key that is not there, in each list.
- **Adversarial review before it is built**, though the step is
  medium: every review so far has found a WRONG, and the census
  found one more. What I would ask it first: a word in braces or
  before `=>` that perl does not read as a string; a place where a
  hash's element is not read as an array's is; and whether the
  oracle check's reading rule lets a test through that shows
  perl's order.

#### What the review found

**Two ways to be WRONG, four shapes perl refuses, three places the
text left a builder to guess, and three findings about the oracle
check** (`briefs/step12-review/`, with eight scripts and their
programs; T223 to T229, 13 more rows of `claims.py`). No answer to
Q1 to Q4 is overturned. Both WRONGs are one thing: **a word stops
being a string when a line end stands beside it.** The amendments,
which D102 records:

- **A word alone in braces is on one line with its braces** (T223):
  only blanks between. Across a line `$h{ true }` is the key `1`
  to perl and `v65` is `A`, in silence, and an ordinary word does
  not compile. The proposal's "whatever the word" was right on one
  line and nowhere else.
- **A word and its `=>` are on one line** (T224): perl quotes every
  word across a line but a `v` and digits, which is a version
  string there. One rule for all of them is stricter than perl and
  needs no list.
- **`keys` and `values` are named unary operators too** (T225):
  T220's refusal is for the four of them.
- **`%` alone checks the count**, and **an odd count is the fault
  for a wrong number of arguments, raised as the sub is entered**,
  before any default runs (T226).
- **After a hash's element in a string** (T227): `[`, `{`, and `->`
  before `[ { @ $` are refused. Step 11a's list said "a second
  `[`", and after `$h{a}` the first is already an index.
- **For D76, `delete` and an assignment to a hash are changes**:
  perl reads freed values there (`(%h, del())` prints a value that
  is gone, and one shape crashes perl). None can be a test that
  asks perl.
- **A slice on the left stores an undef for each target the list
  does not reach**, and so makes it (T228). A slice of one on the
  left is refused, as a slice of one is on the right. A hash that
  is not the last target is refused, as an array is. `@h{...} +=
  1` is refused.
- **`%h` after `return` is list-shaped** (T229): D18's fault.
- **`map { $_ => 1 } @l` stays refused**, for the bare comma in a
  block: `map { ($_ => 1) } @l` says it. (To perl the braces may be
  a hash there, T175.) `$h{$k, }` is refused.
- **The oracle check, which this step is the first to lean on**:
  its reading rule lets an order through three ways (a `sort` whose
  block compares nothing, or logs; a `grep` or `map` that prints,
  between a `sort` and its `keys`; `(keys %h)[0]`), and eight seeds
  agree on a pair of keys often enough that a test of two keys can
  be one seed's accident. And it rejects what shows no order at
  all: `if (%h)`, `my $n = %h`, `my %g = %h`, a `%opts` parameter,
  `keys %h == 2`. **Both are mended at 12a, before any test of a
  hash is written**, each with a fixture in `t/checks/`: the rule
  learns the places a hash is counted, copied or handed to a `%`
  parameter, and rejects a `sort` block that does not compare `$a`
  with `$b` or that does anything else, a block that prints
  between a `sort` and its `keys`, and a slice of `keys`. A test of
  a hash has four keys or more.
- **No fault test asks perl for what crashes it** (T194's kin): a
  `grep` or a `sort` over `values` whose block deletes or assigns
  the hash is a segmentation fault in perl 5.42, and a loop over
  `values` that deletes prints a freed value.
- **What stood**: a word is a string on one line, for all 328 of
  perl's words in every place the proposal names, beside a sub of
  that name and in a string too (8,885 programs); a key is the
  string `.` makes, 113 values in 12 places; perl makes a hash's
  element exactly where it makes an array's, in 45 places; D80's
  orders; T220 for `exists` and `delete`, 700 programs; Q2 as
  amended, 67,483 strings; Q3's order.
- **What it did not cover**: keys past ASCII; large hashes; the
  freeze beyond T217; D36's and D48's faults for a key, beyond
  perl's warning.

#### 12a, as built

**Built** (2026-11-26, by Fable 5.2): the hash itself. Declaring one,
`=>` and the word before it, elements, `exists`, `delete`, `keys`,
`values`, the count, copying, D76 and the orders, and the runtime's
table. 12b has what stands on it: the freeze in a loop's list,
slices, `%opts`, an element in a string.

- **The oracle check's reading rule first** (commit 690f9b5), as the
  review asked, with five fixtures; and three more places a hash is
  only counted, found writing the tests by hand: a hash tested by
  `? :` or behind a `!`, the last target of a `my (...)`, and a
  variable that is called `$values`.
- **The model next, red before any code** (`t/models/hash.py`, commit
  0f31d13), on `interp.py`: a hash is a Python dict. 1500 to 1502,
  about 360 lines on which perl agreed under three seeds, and 21
  programs that fault once each, 1510 to 1530. **1503 is the order
  where perl has no answer**, a `new` test, the first there is: a
  Python dict keeps the order of first storing, which is the
  model's whole claim to know D27. perl agrees with it line for
  line once each line's values are sorted.
- **By hand**: 1540, perl's own answers for what the model does not
  write (every kind of word as a key, numbers and booleans as keys,
  an element hard against each operator, small programs); 1541,
  keys past ASCII, which the review had not covered; 1542, the
  order again, by hand; and 57 refusals, 1550 to 1606, from a table
  of the program, the place and the message
  (`briefs/step12a-refusals.py`), which asks the compiler nothing.
- **In the runtime a hash is the block an array is**
  (`runtime/hash.c`, which `rt.c` includes): its storage holds a
  key and its value by turns in the order stored, so the collector
  marks, frees and counts a hash exactly as it does an array, and a
  hash where a list is wanted is its storage, copied. Over it is an
  index by the key's bytes (FNV-1a, no seed, probed in a line). A
  deleted pair is a hole that every reader steps over; the holes
  are closed, and the index made again, when it fills or more than
  half the pairs are holes. A key that was a number is made a
  string as it is stored, the one allocation there is. **The cost:
  an array's own block is three words longer**, 88 bytes empty
  where it was 64 (D104).
- **The lexer has the words**: `%name` where a value may begin and
  the modulus after one; `=>` as a comma; a word before `=>`, and a
  word alone in a key's braces, as a string, whatever the word, on
  one line (T223, T224). It marks the braces of a key, so that the
  brace that closes one ends a value: `$h{a} % 2`. **The tree keeps
  an array's nodes**, with a flag: a hash, its `my` and its element
  are what an array's are to every walk the checker has, which is
  how D76 and D80's orders came with nothing written for them. One
  node is new, for `exists`, `delete`, `keys`, `values` and the
  count. The generated C calls `rt_helem` where it called
  `rt_elem`.
- **The compiler passed 23 of the model's 24 tests the first time it
  ran them**; the last sorted `values %h`, which waits for 12b, and
  the model takes that list into an array first. Of the 57
  refusals, 50 matched the table the first time; seven were the
  table's own places, and one the compiler's (a builtin's refusal
  pointed at its word, not its hash).
- **Broken on purpose** (`briefs/step12a-mutations.py`: the runtime's
  table and every pass of the compiler): 79 of 84 caught the first time. Five were holes in the tests,
  each closed: `exists $h{k} < N` without brackets; a literal the
  language refuses in the key of `exists`; a change inside that key,
  for D76; the value worked out before the key, which shows only
  when the key has an effect of its own; and `&&=` on a key that is
  not there. **And writing the fourth found a WRONG that is not
  step 12's** (T230): `$a[$i = 2] = $i . "v";` stores `2v` under
  perl, which joins a concatenation as it stores it, after the
  index is worked out, and the compiler printed `0v`, for an
  array's element since step 9 and an interpolated string since
  11a. It is refused now, as D57 refuses its kin: the index or key
  of an element that is stored to may not change a variable that a
  concatenation on the right reads, itself or through a sub (1607
  to 1611; three more breakages, of the refusal, all caught).
- **The sanitizers found a leak the tests could not**: a hash's
  index was not freed as the program ends. One line.
- **The census**: of the 638 probes that waited for this step, **91 now
  print what perl prints**, and none prints anything else: 809 SAME
  (from 718), 67 LOUD, no WRONG. 181 wait for 12b (most for an
  element in a string), 127 for references, 163 are refused by
  design behind their hashes (118 for `@_`, D17) and were moved to
  `by-design/`, 70 are open (40 of them a `$` or `%` with no name
  after it, 7 `exists` or `delete` of an array's element). No probe
  left SAME. `run/` has 2,784 probes now, and the refused are 1,367
  for a later step and 541 open.
- **What the build settled** (D104, the builder's defaults, which
  Stevan confirmed): T230's refusal; until 12b a hash in the list of a `for`, a
  `map`, a `grep` or a `sort`, other than by `keys`, is refused,
  since the freeze belongs to such a list and has no fault test
  yet; `$h {a}` with a blank is refused; `exists $h{k};` and `keys
  %h;` alone are refused as statements that only have a value,
  though perl is silent; `%h{...}` stays out, and the four builtins
  are for a hash alone.
- **What the build found**: `sort(keys %h)` is refused, by step
  10c's rule that `sort` takes no brackets of its own, and it is
  what a Perl programmer writes; nothing is changed, and it is one
  for the review of the census's open refusals. perl is silent
  about `exists $h{k};` as a statement, where the refusal's words
  said it warns: the words are mended. The oracle check's reading
  rule cannot see that a list of `keys` is only counted later, so
  such a line sorts or goes in a `new` test (`TRAPS.md`, "The
  checks themselves").
- **The numbers**: 1,141 golden tests, 142 unit tests, 795
  statements about perl, 52 tests of the oracle check itself;
  green under gcc, clang, and UBSan with ASan, poison on and off.
- **What 12a hands 12b**: the runtime already faults a change to a
  frozen hash (`a hash was changed while a foreach is over it`,
  tested from C, since nothing in the language can freeze one yet);
  the resolver has one line to take out; `"$h{k}"` is refused in
  the lexer with its step in the message.

#### 12b, as built

**Built** (2026-11-26, by Fable 5.2): what stands on a hash. The
freeze in the list of a loop, a `map`, a `grep` or a `sort`; slices,
read, stored to and deleted; a hash as a last parameter; a hash's
element in a string. Step 12 is done with it.

- **The model first, red before any code** (`t/models/hash.py` again,
  committed before the build): 1620 and 1622 to 1624, on which perl
  agreed under four seeds; 1621, the loops with no sort, a `new`
  test, where the order is D27's; and 68 programs that fault once
  each, 1640 to 1707: every binder over every way of naming a hash,
  every change perl survives, a key that is not there in each list,
  an odd count for a hash parameter. **No fault test asks perl for a
  delete or an assignment under a loop over the hash's own values**
  (T194's kin: perl reads freed memory there); those two are the
  runtime's own tests, in C.
- **The first cases were wrong in a way the oracle would have
  caught and the model could not**: several printed a loop's
  variable over an unsorted hash, which is perl's own order. They
  were rewritten so that no block reads the value it is handed, and
  a `grep` or a `sort`, which hand their list on, is over a sorted
  one.
- **The oracle check's reading rule learned two more shapes**, each
  with a fixture it must pass and one it must fail: a loop or a
  `map` over a hash whose block never reads what it is handed, and a
  hash handed to a sub whose last parameter is a hash. It is still
  by pattern.
- **By hand**: 1710, perl's own answers for small programs with all
  four; and 42 refusals, 1720 to 1761, from a table
  (`briefs/step12b-refusals.py`). Seven of the table's comments
  about perl had been written before perl was asked, and were
  wrong; each is perl's own words now.
- **The build was small, because 12a had made a hash an array's
  node**: the resolver stopped refusing a hash in a list and put it
  in the set a loop freezes (not for `keys`, not in a string); the
  runtime's freeze already took a hash. A slice of a hash is the
  slice node with the flag; on the left of `=` a slice, an array's
  too, is the one target of a list assignment; `delete` of a slice
  is the hash builtin with a list of keys. The lexer lets a brace
  hard after `@name` open keys, takes `%` alone in a signature, and
  in a string reads `$h{word}` and `$h{$k}` and nothing else. The
  runtime gained seven small functions.
- **The compiler passed all of the model's tests the first time but
  for the words of one fault**: the model said an array was changed
  where the runtime says a hash was. The model was wrong.
- **Broken on purpose** (`briefs/step12b-mutations.py`): 49 of 54
  caught the first time. Two were holes, each closed by a refusal: a
  change hidden in the keys of a `delete` of a slice, and a hash
  parameter named in a D76 refusal. Three were the script's own
  mistakes, breakages that changed nothing; two are taken out and
  one mended.
- **Decided on the way** (Stevan's, under D100): a slice is the one
  target of its assignment, for now; `($x, @h{...}) = ...` is
  refused.
- **What the build found**: `1 .. %h` as a loop's list names the
  hash and freezes it, as `$#a` names its array, where `1 .. keys
  %h` does not; `"$h{$i}"` on the right of a store to `$h{$i =
  ...}` is refused by T230's rule though perl reads that piece
  early, the rule being wider than it has to be.
- **The census**: of the 181 probes that waited for 12b, **83 print what
  perl prints**, 58 are refused by design behind what they waited
  for, 22 wait for step 16 and 4 for references, 10 are open, and 4
  fault where perl carries on. No probe left SAME, and none is
  WRONG. With the other session's D105 on the same branch the file
  stands at 1,019 SAME, 124 LOUD, 2,120 REFUSED (1,233 for a later
  step, 887 open) and one that cannot be judged, of 3,264 run: a
  loop over `values` whose sub stores to the hash, which perl
  answers by its own order and this faults.
- **The numbers**: 1,253 golden tests, 146 unit tests, 806 statements
  about perl, 55 tests of the oracle check itself; green under gcc,
  clang, and UBSan with ASan, poison on and off, on the tree as
  merged with D105.

### 13. References and nested data

Referee: perl. Size: large.

**Proposed 2026-11-26, by Fable 5.2. Stevan, before he read it: "do
not ask me questions, I will only agree with your recommendations
anyway", so each question is answered with its recommendation, as
D106 to D113, his to overturn.** The outline this replaces said:
`\@a`, `\%h`, `\$x`, `[ ]`, `{ }`, the arrows, postfix dereference,
`ref`; writing through undef as perl, reading through it a fault; a
reference as a string or a number, and `==` and `!=` only; cutting
dereference without braces. Traps: T12, T42, T48 to T50, and T231 to
T248, found writing this; 43 rows of `briefs/claims.py`, all run
under 5.42.0. About 230 programs were run.

**The census**: 795 probes wait for this step. 372 of them use
nothing a later step brings (closures, `bless`, `die`, regexes,
`local`); of those 171 use a dereference without braces and 45 a
reference to an element, both cut below. So perhaps 150 will come
through; the step's account will say.

#### The picture

**A reference is a value that says where a container is.** Until
now every container had one name, and every rule that keeps the
language from being WRONG (D76's order, D77, D57, T230's) is a walk
over names. A reference is a second way to a container, one no walk
can follow. Two things carry the step:

1. **The freeze was always on the container** (the runtime's block),
   so a loop over `$r->@*` freezes what `$r` points at, whoever
   stores to it and by what name. Nothing new.
2. **The walks get one more name, "what references reach"** (D109):
   every read through a reference names it, every store through one
   changes it, and so does a store to a variable whose reference is
   taken anywhere in the program. That is sound and blunt: it
   refuses `say $o->{name}, bump($o);` when `bump`, or anything it
   calls, stores through any reference at all. The message says to
   take the value into a `my` first, as D76's does.

In the runtime an array or a hash is already a block of the
collector's that its variable's slot points at, and `my @a` makes a
new one each time it is reached, so `\@a` is that pointer with
another tag. Only `\$x` needs something new: a variable whose
reference is taken lives in a cell on the heap, which step 14's
closures want too.

#### The language at step 13

**13a. References to arrays and hashes, and elements through them.**

- **`[ LIST ]`** is a new array holding copies of the list, and a
  reference to it; **`{ LIST }`** a new hash, as `my %h = LIST`
  makes one (a key twice keeps its first place and last value; **an
  odd count is a fault**, T244). **`\@a`** and **`\%h`** are
  references to the variable's own container.
- **`EXPR->[I]`**, **`EXPR->{K}`**: the element. What may stand
  before the arrow: a scalar variable, an element, a call, brackets
  round one value, `[ ]` and `{ }` themselves. **Between two
  subscripts the arrow may be left out**: `$a[0][1]`, `$h{a}{b}`,
  `$r->[0]{k}`. After a variable it may not: `$r[0]` is an element
  of `@r`, as it always was. Indexes and keys are step 9's and 12's.
- **Reading through what is not a reference is a fault** (D107):
  `undef where a reference is wanted` when the thing read through is
  undef (a variable, or an element that is undef or not there),
  `not a reference to an array` (or `to a hash`) for anything else.
  perl makes the container on the way, in silence (T231, T233,
  T48 to T50), the variable itself included: `my $r; my $x =
  $r->{a};` leaves `$r` a hash. `exists` and `delete` read (T231).
- **Storing through undef makes it**, as perl does (T248): the
  target of `=`, of an assigning operator or of `++` and `--` may be
  a chain, and every hop on the way that is undef or not there
  becomes a new array or hash, by the subscript that follows it.
  `$h{a}{b} = 1`, `$r->[0]++`, `$h{y}{z} //= 4`; `&&=` too (T233).
  A hop that is defined and not the right reference faults, an
  empty string and `false` included (T234).
- **A reference as a value** (D112): true; defined; `==` and `!=`
  between two references say whether they are one container (T241).
  **Anywhere else a number or a string is wanted it is a fault**: `a
  reference where a number is wanted`, `a reference where a string
  is wanted`. So arithmetic, `<`, `eq`, `==` against what is not a
  reference, `.`, a string it stands in, `say`, a hash's key, `x`,
  `length`, `++`, `sort`'s default order, `join`. perl answers each
  with an address, in silence (T241, T42).
- **`ref EXPR`**: `ARRAY`, `HASH` (and `SCALAR`, `REF` at 13c), and
  the empty string for anything else, undef too. A named unary
  operator, with brackets or without, under D41's rules: `ref $r eq
  "ARRAY"` is as it reads and `ref $r . "x"` is refused (T242).
- **Copies are shallow** (T245): `my @c = $r->@*;` copies the
  values, and a value that is a reference still points where it
  did. `([0]) x 2` is one reference twice.
- **`{` and `[`** (D113). Where a value may begin, `{` is always a
  hash and `[` an array, as perl has it (T243). Where a statement
  may begin `{` is a block, as it was; and the three places perl
  guesses stay refused or become so: a block that starts with a
  word or a string and then `,` or `=>`, or is empty (T116); `{`
  first in the block of a `map`, `grep` or `sort` (T175; `+{ ... }`
  says a hash); `{` first after `say` or `print`.
- **The order of a statement** is D80's with the chain for the
  index: for `=` the right side, then the chain left to right,
  making as it goes, then the store; for an assigning operator and
  a step the chain, then the right side. **T230's rule holds
  through a reference** (T238).
- **D109's name**, in every walk: `checkOrder` (D76), D77, D57 and
  D69's rows of dots, T230. A read through a reference names "what
  references reach" and whatever its chain names (so `say $r->[0],
  ($r = [7])->[0];` is refused for `$r`: perl prints a freed value
  there, T236); a store through a reference changes it; a variable
  that has a `\` anywhere in the program is named and changed under
  both its own name and that one; a sub changes it if it, or a sub
  it calls, does.
- **The collector** walks from a container to what it holds with a
  stack of its own, not C's; a cycle is collected like anything
  else (D26).

**13b. The whole container through a reference.**

- **`EXPR->@*`**, **`EXPR->%*`**, **`EXPR->$#*`**, and the same with
  braces round: **`@{ EXPR }`**, **`%{ EXPR }`**, **`$#{ EXPR }`**
  (D108). Each stands wherever `@a`, `%h` and `$#a` may: in a list
  (flattened), where one value is wanted (the count), copied by `my
  @c = ...`, as the array of `push`, `pop`, `shift`, `unshift` and
  `splice`, under `keys`, `values`, `sort`, `reverse`, `join`,
  `map`, `grep`, in the list of a `for`, among a call's arguments,
  after `return` (list-shaped, D18), and assigned to: `$r->@* =
  LIST;`.
- **Slices**: `EXPR->@[I, J]` and `EXPR->@{K1, K2}`, read, and as
  the one target of a list assignment (D100); `delete EXPR->@{...}`.
- **Through undef**: `push`, `unshift`, `splice`, an assignment to
  the whole and a slice on the left make it (T248). **Every other
  use is D107's fault**, where perl dies for half of them
  (assignment from it, the count, `sort`, `reverse`, `join`) and
  makes it in silence for the other half (`for`, `map`, `grep`,
  `keys`, `values`, a call's arguments, a slice, `pop`, `shift`,
  `->$#*`: T232).
- **A loop freezes the container, not the name** (T237): the
  reference is worked out once, as the loop starts; what it points
  at is frozen while the loop runs, by every rule 9b and 12b have
  (not through `keys`); assigning to `$r` in the block is allowed
  and changes nothing of the loop. `map`, `grep` and `sort` alike.
- What stands in the braces of `@{ }` is an expression that gives
  one value; **a word alone there is refused** (`@{name}` is `@name`
  to perl).

**13c. References to scalars.**

- **`\$x`**, where `$x` is a `my` variable or a parameter; **`EXPR->$*`**
  and **`${ EXPR }`**, read and stored to, the target of every
  assigning operator and step. `ref` gives `SCALAR`, or `REF` when
  the scalar holds a reference. Reading through undef is D107's
  fault; storing through undef makes a new scalar (T248).
- **A `my` that is reached again is a new variable** to every
  reference taken (T240), an array and a hash too (they already
  are).
- **Not** (D110): a reference to a loop's variable, `$_`, `$a` or
  `$b` (D17, T12: it would reach into the list); to an element,
  `\$a[0]`, `\$h{k}` (to perl the element lives on after `shift` or
  `delete`, T239; here an element is a place in a row); `\(LIST)`
  and `\` before a slice (a list of references to each, T239); `\`
  before a value, a call or `my`.
- In the runtime such a variable's slot holds a cell, and every use
  of the variable goes through it; the resolver marks the
  declarations that have a `\`. Step 14 will mark the captured ones
  the same way.

**13d. In a string** (D111).

- After a scalar variable or an element in double quotes, a chain:
  `"$r->[0]"`, `"$r->{k}"`, `"$h{a}{b}"`, `"$a[0][1]"`,
  `"$r->[0]{k}[1]"`, each subscript one D91 or D99 allows (a whole
  number or a scalar variable; a word or a scalar variable). To perl
  the chain goes on as long as `[`, `{` or `->[`, `->{` follow hard
  (T247), so those are taken as subscripts now, where 11a and 12b
  refused them, and refused when they are not one of the shapes.
- `"$r->@*"` and `"@{ CHAIN }"`, joined with one space;
  `"$r->$#*"` and `"$#{ CHAIN }"`; `"$r->$*"` and `"${ CHAIN }"`;
  `"$r->@[I, J .. K]"` as an array's slice is. CHAIN is a scalar
  variable with or without subscripts.
- **Refused for good**: `"@{[ ... ]}"` and `"${\ ... }"`, which put
  code in a string (the message says to say it outside the string);
  a hash's slice in a string, as 12b has it.

**Cut by D108**: `@$r`, `%$r`, `$$r`, `$#$r`, `$$r[0]`, `$$r{k}`,
`@$r[...]`, in code and in strings (T246: `$$r[1]` is `${$r}[1]`, an
element of what `$r` points at, and never `${$r[1]}`); a subscript
after braces, `${$r}[0]`, `@{$r}{...}`, which the arrow says; `%h{...}`
and `->%[...]`, the key-and-value slices (no probe uses one); `exists`
and `delete` of an array's element stay refused. Each refusal's
message gives the spelling that is in.

#### What perl does that the obvious build gets wrong

- **A read makes the variable** (T231), and what dies and what
  makes is by the operator (T232). One fault for all of it.
- **An element through a reference is read late** like any other
  (T235): `say $s->[0], f($s);` prints what `f` stored. D109.
- **perl prints a freed value** when a later part of a list
  replaces what an earlier part read through (T236). No test asks
  it to; D109 refuses the shapes.
- **An interpolated string is made where it stands** (T235, as
  T196), so it names nothing.
- **`{ $x => 1 }` as a sub's last statement is a block** to perl,
  and `{ "$x" => 1 }` a hash (T243). As a value both are hashes.
- **`my %h = {a => 1};`** warns; here it is one value, an odd
  count, a fault (T244). `my @a = [1, 2, 3];` is one element.
- **`ref $r . "x"`** is the empty string (T242).
- **A chain in a string goes on** (T247): `"$r->[0]->[1]"` is two
  subscripts, `"$r->[0]{x"` does not compile, and `"email@$r"`
  interpolates.

#### The decisions, each the recommendation

- **D106: four sub-steps**, 13a to 13d as above, each green and
  committed. Rejected: one step.
- **D107: reading through undef, or through what is not there, is a
  fault, everywhere; storing makes it.** Rejected: perl's own
  behaviour for elements (one more wart kept, and a `keys` that
  shows phantom keys); perl's exactly (a table of which operator
  dies and which makes). **A fault can be made to agree later and
  no program changes; the other way round breaks programs.** The
  cost is real: `if ($seen{$x}{$y})` faults where `$seen{$x}` was
  never stored, and is written `if ($seen{$x} && $seen{$x}{$y})`.
- **D108: the arrows and the postfix forms; braces for the whole
  container; nothing without braces.** As the outline had it and
  Stevan's style guide does. The cost: 237 of the 795 waiting probes
  use a spelling without braces. Rejected: `@$r`, `%$r` and `$$r`
  alone (the commonest spelling in old Perl, and a third way to say
  one thing; it can be let in later, and nothing would change
  meaning); everything perl takes (T246's precedence).
- **D109: the walks get one name for everything a reference
  reaches.** Rejected for now: guarding at run time, by freezing
  what an expression has read through a reference until the
  expression is done (precise to the container, and more generated
  code, with a fault test for every shape). **It is the next move
  if the census shows the refusals bite**: a refusal that becomes a
  guard changes no program that compiled.
- **D110: `\` takes a named array, a named hash or a `my` scalar.**
  Rejected: references to elements (every element would have to be
  a cell); no scalar references until step 14 (the cell is step
  14's too, but 121 probes take `\$x`).
- **D111: in a string, chains and the whole-container forms; no
  code.**
- **D112: a reference is true, defined, and `==` or `!=` to another;
  any other use as a number or a string is a fault** (D14).
- **D113: `{` where a value may begin is a hash; where a statement
  may begin, a block; perl's guesses are refused.**

#### Tests

A model, `t/models/ref.py`: Python's lists and dicts are references
already, so the model is short; it writes programs over the edges
(every kind of hop, missing and undef and wrong, at every depth, read
and stored; identity; shallow copies; cycles; the freeze through two
names) and their output, and the oracle check holds perl to it. A
fault test for every fault, at its edge, each printing something
perl prints too before it stops. Refusals from a table by hand. No
test prints a reference, compares two by `<`, or asks perl for
T236. The collector: a long chain (a list linked a million deep)
under the stress knob, and a cycle dropped under the cap.

#### How it moves the other files

`SURFACE.md`: the rows for references move to In or to Cut by D108
and D110. `DIFFERENCES.md` gains rows: no dereference without
braces (Feel: high; Met: often), a read through undef faults (high,
often), no reference to an element (low, seldom), no reference as a
string (low; debugging prints), D109's refusals (a guess: medium,
sometimes). The census: its table loses step 13's rows and says
what moved.

#### What the review found

An adversarial review (2026-11-27, a reader who did not write this,
with perl; `briefs/step13-review/`, 315 programs and `FINDINGS.md`)
found **three ways to be WRONG**, one place where a builder's guess
could be, and three shapes perl refuses. No decision was overturned.
**D114** has what is done about each, the builder's defaults under
Stevan's standing instruction. Where this section and the text above
differ, this section is right.

- **Making a hop is a store to whatever held the undef** (T249). To
  perl `push $r->@*, 1` assigns `$r` when it was undef, and that
  shows wherever `$r` is read late: `for my $v ($r, $r) { ...; push
  $r->@*, 1 }` sees `u` then `d`; `my @l = ($cfg, get());` has the
  hash `get` made. **So in every walk a store through a chain also
  changes the head of the chain**, the variable or the container
  the chain starts from, and D76 and D77 then refuse these as they
  refuse any change. In the runtime making a hop is a store: it
  checks the freeze.
- **A store through a loop's variable, `$_`, `$a` or `$b` that holds
  undef is a fault**, `undef where a reference is wanted` (T250):
  to perl the variable is the element, and the array it makes lands
  in the list; a copy has nowhere to put it. Through a parameter it
  makes, in the copy, as perl does.
- **A list on perl's stack holds no count** (T251): replace the
  last reference to an array while `map`, `grep`, `sort`, or a
  `for` over more than the one array, walks it, and perl prints
  freed values or dies. **So D77 covers, with no exception, every
  scalar that a chain in the list of a `for`, `map`, `grep` or
  `sort` reads through, and every container along such a chain is
  frozen, not only the last.** This withdraws "assigning to `$r` in
  the block is allowed" (T237's third program is refused).
- **Only a variable or an element can be made** (T252): `f()->[0] =
  5;` with `f` giving undef dies in perl, and so do `($r ||
  $s)->[0] = 5` and brackets round any value. A store through an
  undef that is not a variable or an element, at the head of a
  chain, is D107's fault. `($c ? $r : $s)->[0] = 5` makes `$r` in
  perl; here the head is no variable and it faults.
- **In a string, after the braces of `${ }`, `@{ }` and `$#{ }` and
  after `->$*`, `->@*` and `->$#*`**: `[`, `{`, and `->` before `[
  { @ $` are refused (T253: after the braces perl reads on, after
  the postfix forms it stops).
- **`{` is refused first inside `say(` and `print(`** too, and
  **first inside the braces of a dereference** (`%{ {} }` does not
  compile); **a word alone is refused in all four brace forms**,
  `true`, `false` and `undef` among them (T254).
- **A file's variable has one cell from the start** (T255): a sub
  may take `\$x` before the `my` has run, and the `my` stores
  nothing, as step 8 has it.
- `defined` and `length` of a whole container through a reference
  are refused as they are of `@a` (T256). A slice through a
  reference among a call's arguments faults for what is not there,
  as 9b's and 12b's do. A number first in a statement's `{` counts
  as a word in perl's guess; the refusal stands, and its message
  says so.
- **What stood**: D109 for names (42 programs: late reads through a
  sub's return, a literal, an inner array, a shallow copy, `values`,
  a slice); interpolated strings made where they stand; T230
  through a reference; D112; 13c's cells; D113 where a value may
  begin (74 programs); 13d's chains (38); all 18 of the proposal's
  claims. The order of making is perl's: the right side, then the
  chain left to right, and an index's call sees the hop before it
  already made.

#### 13a, as built

**Built** (2026-11-27, by Fable 5.2, alone overnight under Stevan's
standing instruction): references to arrays and hashes, and elements
through them. **The Size line**, large, is the whole step's; by the
workbench's `docs/MODELS.md` 13a alone is a large sub-step for this
model, the compiler's every pass and the collector, and it took one
session, as 12a did.

- **What is in**: `[ LIST ]`, `{ LIST }`, `\@a`, `\%h`; `EXPR->[I]`
  and `EXPR->{K}`, the arrow left out between two subscripts; read,
  with D107's faults; stored to with `=`, every assigning operator,
  `++` and `--`, making each hop (only a variable or an element, and
  not a read-only one: D114); a target through a reference in a list
  assignment too, its hops made in turn after the right side; `exists`
  and `delete` through a chain; `ref`; a reference true, defined, `==`
  and `!=` by identity, and a fault wherever else a number or a string
  is wanted (D112), every runtime operator and builtin with its fault
  and a fault test; D113's braces; D109's name in every walk, with
  D114's change of a chain's head; the freeze of every container a
  chain in a binder's list goes through; the collector's walk by a
  stack of its own. **Nothing of 13a's scope is left undone.**
- **The tree** (for 13b to 13d): `chain` (`head`, `index`, `hash`) is
  an element through a reference, its head any expression; `anon` (`items`,
  `hash`) a new container; `ref` (`of`, an `array` node; 13c's `\$x`
  gives it a `var`); `hashop` has `chain` for `exists` and `delete`
  through one. 13b's whole container through a reference should be a
  node of its own with a `head` as `chain` has, and reuse `genChain`
  (codegen.ts), which works a chain out to its last container, reading
  through or making as it goes, and records each container it passes
  for the freeze while a binder's list is built (`Code.frozen`). In the
  resolver a binder whose list holds a chain gets a second hidden
  declaration, `the frozen`, whose slot holds those containers
  (`Each.frozen`); 13b's `->@*` in a loop's list is the same freeze.
- **The runtime** (`runtime/ref.c`, which rt.c includes): the tags
  `RT_TAG_AREF` and `RT_TAG_HREF`, whose payload is the container's
  block; `rt_aref`, `rt_href`, `rt_deref` (the fault for undef and for
  what is not the reference wanted; it gives the container as the
  value an array's or a hash's variable holds, so every element
  function takes it), `rt_vivify` (a variable stored through),
  `rt_elem_hop` and `rt_helem_hop` (a hop of a store: read, or made,
  which is a store and checks the freeze), `rt_ref`, and
  `rt_frozen_add`, `rt_freeze_all`, `rt_thaw_all`. **13c's `\$x`
  needs `RT_TAG_SREF` and a cell; `a_scalar` (rt.c) is the one list
  of what a scalar may hold, and `to_str`, `numeric`, `rt_is_true`
  and the two `==` are where a new reference kind is taught.** The
  collector's stack of containers still to walk is in the context
  (`marks`), malloc'd, kept between collections, freed with the heap,
  and not counted against the cap.
- **Tests**: 1810 to 1814 from `t/models/ref.py` (Python's lists and
  dicts are references already; the model works every path into four
  structures and just off their edges, stores from undef and into
  them, the assigning operators and steps, and writes references as
  values, loops and subs by hand from the definition), on which perl
  agreed under all eight seeds the first time; 90 programs that fault
  once, 1820 to 1909: every way to read or store through what is not
  the reference wanted, each head that may not be made, 45 operators
  and builtins given a reference, the freeze through a second name and
  through a chain in each binder's list; 1910 to 1982, 73 refusals
  from a table by hand (`briefs/step13a-refusals.py`, each comment
  perl's own words, pasted by the script's `--perl`); 1983, a list
  linked a million deep under the stress knob, and 1984, 600,000
  containers in cycles dropped under a cap of 8 MB; the runtime's own,
  `runtime/tests/ref.c`, four unit tests: the chain a million deep
  and a cycle collected, `rt_deref`'s faults, what a store makes and
  the freeze of a hop, and every operator's fault for a reference.
  **The model was not committed red before the build**, as 12b's
  was: the runtime and the passes came first, the model after, and
  the compiler agreed with it and perl on every line but where the
  model's own text was wrong (a `my $v` declared twice, `sort(keys
  %h)`, a sub in a block, a fault's line counted from the wrong
  header).
- **Builder's defaults** (none of them a decision; each the simplest
  answer that cannot be WRONG): `ref` without brackets before a binary
  operator is refused, and only `ref` (T242); a blank between two
  subscripts, `$a[0] [1]`, `$h{a} {b}`, and after an arrow, `$r->
  [0]`, is refused, where perl takes all three; a subscript after a
  list slice, `(LIST)[0][1]`, stays refused (perl takes it); `exists`
  and `delete` through a chain take one that starts from a variable,
  and `++` before a chain one that does, where `f()->[0]++` is taken;
  brackets round a variable are the variable, `($r)->[0] = 5` making
  `$r` as perl does; `{` after a word is a new hash only after
  `return`, a named unary operator, a function, `join`, `reverse`,
  `say` and `print`, and a block after any other word, so that a
  later step's `try {` is a block with nothing to change; **a chain
  anywhere in a binder's list freezes what it goes through**, inside
  an index too, as an array named anywhere there is frozen, but not
  in a range's ends, which are numbers once worked out, nor in a
  `map`'s or a `sort`'s own block; a target through a reference in a
  list assignment is in, its hops made after the right side is
  copied, so `($r->[0], $r->[1]) = ($r->[1], $r->[0])` swaps;
  **making is held to what the right side *is***, not to what it
  names (`aliases` in checker.ts): `$a[0][0] = $a[0]` and `($q->[0],
  $x) = ($q, 1)` are refused (perl takes the value after the hop is
  made, T249), while `$m[$i][$j] = $m[$i - 1][$j]` is in, since a hop
  is made only where there was undef, which frees nothing; T129's
  lost assignment is not extended to a chain, which perl assigns
  (T259); `[ ]` and `{ }` are no constants for D53 (perl does not warn
  of `if (my $r = [1])`).
- **What the build found**: T258, perl crashing on `map { $r = [7];
  $_ } ($r->[0], $r->[1])`, which D77 with D114 refuses; T259, perl
  assigning `$t .= ($r->[0] = $x . $z)` (and an element of a named
  array or hash: T129's rule for an element is stricter than perl's,
  and stays); T340, `say {a => 1}->{a}` taken by perl for a hash,
  refused all the same. A frozen list built in the slot it is kept in
  was clobbered by a `sort` in the same list, whose `$a` had the slot
  first, which the model's `map ... sort` caught: the containers are
  gathered in a temporary and put in the slot once the list is built.
  And step 14's review found that a sub ending in an assignment of a
  list gave undef where perl gives a count (T257, a WRONG since step
  9); it is the fault for a sub with no value now, D78's own words,
  in a commit of its own with nine fault tests, 1800 to 1808.
- **Old tests moved**: the refusals of 11a, 12a and 12b whose
  messages named step 13 name 13b, 13c or 13d now; 474, 1557 and 1558
  (an element of an element) are fault tests and 1559 a `same` test.
  The tables in `briefs/step11a-refusals.py` and the rest are the
  record of their steps and keep the old words.
- **Broken on purpose** (`briefs/step13a-mutations.py`): 61 of
  69 caught the first time. Seven were holes in the tests, closed by
  1985, by hand with perl's answers (the right side before the chain;
  a list assignment's hops made; `\@a` in a loop's list, which freezes
  nothing; a new array, which is no constant for D53; an operator
  after a new hash) and by two refusals, 1986 and 1987 (a `delete`
  through a reference after a read through one; T230's rule for a key
  that is not the last). One was the script's own: `arrowable` in
  parser.ts is asked only where an arrow may already stand, so
  breaking it changes nothing, and it is taken out of the script.
- **The census**: of the 795 probes that waited for step 13, **51
  print what perl prints**, 32 fault (reading through undef, and the
  freeze) and 3 cannot be judged (perl's hash order); 233 are refused
  by design and moved to `by-design/` (175 for D108, a dereference
  without braces; 22 behind references for D17, 14 for D109, 12 for
  D19, 5 for D110, five for others); the rest wait for 13b (36), 13c
  (30), 13d (76), 14 (172), 17 (113) or the steps after (11), and 38
  are open, 22 of them for `open`. Of the probes that had been open,
  68 more are refused by design for D108 and 78 now say they wait for
  13b or 13c. No probe left SAME, and none is WRONG. **1,070 SAME,
  157 LOUD, 1,732 REFUSED (954 for a later step, 778 open), 4
  UNJUDGED, of 2,963 run**, and 2,617 by design. D109's refusals met
  14 probes, all programs that hunt for perl's order of reading:
  whether they bite real code is still unknown, and a guard at run
  time is D109's own next move if they do.
- **The numbers**: 1,435 golden tests, 151 unit tests, 885 statements
  about perl, 55 tests of the oracle check itself; green under gcc,
  clang, and UBSan with ASan, poison on and off.

#### 13b, as built

**Built** (2026-11-27, by Fable 5.2, alone under Stevan's standing
instruction): the whole container through a reference. **The Size
line**, large, is the whole step's; 13b alone is a medium sub-step for
this model by the workbench's `docs/MODELS.md` (every pass of the
compiler, nothing in the runtime), and it took one session with the
D10 commit before it.

- **What is in**: `EXPR->@*`, `EXPR->%*`, `EXPR->$#*`, `@{ EXPR }`,
  `%{ EXPR }`, `$#{ EXPR }` wherever `@a`, `%h` and `$#a` stand: a
  list, one value (the count, the last index), `push`, `pop`, `shift`,
  `unshift`, `splice`, `keys`, `values`, `scalar`, the list of a
  `for`, a `map`, a `grep` and a `sort`, a call's arguments, `return`
  (list-shaped, D18), `=` and the last target of a list assignment;
  the slices `EXPR->@[...]` and `EXPR->@{...}`, read, the one target
  of a list assignment, and `delete` of a hash's. D107's fault for
  every read through undef or what is not there; `push`, `unshift`,
  `splice`, an assignment and a slice on the left make what they go
  through, by `genChain`'s hops, a variable or an element and nothing
  else (T252), not a read-only one (T250). A loop over one freezes the
  container and every container on the way (D114, T251), not through
  `keys` or a count. D109's name in every walk: the whole container
  names what references reach and its head, a builtin through one
  changes what references reach, and `push`, `unshift`, `splice` and
  the assignments change the head they may make (T249). D108's cuts
  and D114's refusals, each with its message. **Nothing of 13b's scope
  is left undone.**
- **The tree**: `deref` (`head`, `hash`, `last`), and a `deref` on
  `arrayop`, `hashop` and `slice` for what they reach through a
  reference, their `name` the empty string. In the code generator
  `genDeref` is `genChain` of a chain whose last link is the deref
  (the container its head points at, read through or made), and `box`
  gives a builtin's or a slice's container, a named one's slot or
  that. In the lexer a postfix form is one token (`->@*`, `->%*`,
  `->$#*`, and `->@` before a slice's bracket), and the braces are a
  `cast` token and a brace marked `deref`. **The runtime gained
  nothing**: a container through a reference is the very value a
  variable's slot holds (`rt_deref`), so every array and hash function
  takes it.
- **Builder's defaults** (none of them a decision; each the simplest
  answer that cannot be WRONG; Stevan accepted them, 2026-11-27, and
  they stand as decided): what may stand before a postfix form
  is what may stand before an arrow, and in the braces any expression
  of one value; **a subscript or an arrow after the braces is refused
  wherever it stands**, past blanks and the end of a line (perl reads
  on, T343), and after a postfix form (perl does not compile it, or
  dies); a slice of one through a reference is in (perl does not warn
  of it, as it does of `@a[0]`); `sort $r->@*` is a list, with the
  arrow hard against the variable, and `sort $r ->@*` stays refused
  (T345); a builtin takes the whole container as one term beginning
  with a scalar variable, `@{`, `%{`, a bracket, `[`, a new hash or a
  call (so `keys +{...}->%*` is refused; `keys %{ +{...} }` says it);
  `scalar` of `$r->$#*` is refused, as `scalar($#a)` is; **`keys` and
  a count freeze nothing** in a loop's list, `values`, the whole and a
  slice freeze every container on the way; an assignment works out its
  right side, then the head, then makes and stores, and `push` and
  `unshift` make their container before their list (T344, perl's
  orders); only a named array sorted into itself is sorted in place
  (T341: through a reference perl copies, and drops nothing); D77
  refuses a loop whose block may make its list's head (`push
  $r->@*` in a loop over `$r->@*`), since the push may assign `$r`, as
  13a refuses a store through a chain there; the oracle's reading rule
  reads `%{ ... }` and `HEAD->%*` as it reads `%h` (fixtures both ways
  in `t/checks/`).
- **What the build found**: T341 (an in-place sort is a named array's
  alone), T342 (perl crashes on three shapes D109 refuses: a list that
  replaces what an earlier part read the whole of, a `push` whose list
  does, a `map` whose block does), T343 (a subscript after the braces
  past a blank or a line's end), T344 (the orders of making), T345
  (`sort $r->@*`). 20 rows of `briefs/claims.py`.
- **Tests**: 2000 to 2003 from `t/models/whole.py` (Python's lists and
  dicts again; the model writes a `show` sub into each program, and
  prints every structure the program builds by it), on which the
  compiler and perl agreed with the model once the model's slices past
  the end stood outside a `map`'s list (T177); 2004 by hand with
  perl's answers (the orders, T341, the count where one value is
  wanted, the heads, what a value's end lets follow the braces, what
  `keys` and a count do not freeze); 2020 to 2101, 82 programs that
  fault once: every
  read of the whole container through undef (19 uses of an array, 9
  of a hash), through what is not there, through the other kind, a
  number, a string; every store that may not make; the odd list;
  before the start; every change to a frozen container by another
  name, from a block, a `map`, a `grep`, a `sort` and a sub; a slice
  past the end where perl would make it; 2110 to 2175, 66 refusals
  from a table by hand (`briefs/step13b-refusals.py`, each comment
  perl's own words, pasted by its `--perl`). 1915 to 1922, 13a's
  refusals of what 13b takes in, are `same` tests now; seven refusals
  of other steps say their message's new words. **1,843 golden tests,
  156 unit tests, 1,065 statements about perl, 70 tests of the oracle
  check itself.**
- **Broken on purpose** (`briefs/step13b-mutations.py`): 63 of 68
  caught the first time, six of them breakages of the runtime that 13b
  leans on and 62 of every pass of the compiler. The five holes, each
  closed: an assignment to the whole container as the last target of
  a list assignment, to a frozen array (2086); the end of a value after
  the braces, which only `x`, `%` and `.` after them show (2004); what
  `keys` in a loop's own list freezes, which a `sort` round them hid
  (2004); **a `push` through a chain making the variable its chain
  starts from, which an earlier part of a list names**, `my @l = ($h,
  push($h->{m}->@*, 1));`, where perl's list holds `$h` itself, made a
  hash by the push (2174); and **the whole container as a list among
  a call's arguments**, which makes a scalar variable before it a place
  that a later argument may change, `f($x, $r->@*, ($x = 5))`, perl
  giving `5 2 5` (2175). Each of the last two would have been a WRONG
  had its rule been missing.
- **The census**: of the 105 probes that waited for 13b, **41 print
  what perl prints**, 8 fault (6 for D107, reading a whole container
  through undef in a `for`, `keys` or `scalar`, and 2 for the freeze),
  36 are refused by design and moved to `by-design/` (24 for `$_[0]`,
  D17; 3 each for D108 and D109, all three of D109's order-hunters
  whose perl prints what was stored later; 2 for D114, 2 for D102, one
  each for D77 and D78), and the rest wait for 13d (8), 17 (5), 13c and
  18 (one each) or are open (5, three of them `scalar @{...}` with no
  brackets). No probe left SAME, and none is WRONG. **1,178 SAME, 172
  LOUD, 1,525 REFUSED (736 for a later step, 789 open), 4 UNJUDGED,
  of 2,879 run**, and 2,701 by design.
- **What 13c needs**: `\$x` and the cell (13a's notes stand); `${`
  is refused in the lexer's `$` branch, where 13b's `cast` (which
  takes `@`, `%` and `$#`) would take `$` too; `->$*` is refused in
  the arrow branch beside 13b's `WHOLE`; the `deref` node would gain a
  kind for a scalar, and `genDeref` already makes or reads through
  what its head points at. **What 13d needs**: the lexer's string
  pieces (`variable`, `Piece`) have no chain and no whole container;
  T253's rules for what follows them in a string are D114's.

#### 13c, as built

**Built** (2026-11-27, by Fable 5.2, alone under Stevan's standing
instruction): references to scalars. **The Size line**, large, is the
whole step's; 13c alone is a medium sub-step for this model by the
workbench's `docs/MODELS.md` (every pass of the compiler, a small piece
of the runtime), and it took one session, with a fix to 13a's tests
(T351) in a commit of its own before it.

- **What is in**: `\$x` of a `my`, a parameter or a `catch`'s variable;
  `EXPR->$*` and `${ EXPR }`, read, the target of `=`, of every
  assigning operator and of `++` and `--` (`++${ $r }` too), and a
  target of a list assignment; D107's faults for every read through
  undef or what is not there, `not a reference to a scalar` for the
  wrong kind; a store that makes the scalar where its head is undef, a
  variable or an element, not a read-only one (T250) nor anything else
  (T252); `ref` gives `SCALAR`, or `REF` when the scalar holds a
  reference; a reference to a scalar true, defined, `==` and `!=` by
  identity, and D112's fault at every operator and builtin; thrown by
  `die` and caught as itself (D142). **A `my` reached again is a new
  cell** (T240), a sub's `my` and parameters at every call, a C-style
  `for`'s first part one for the loop, a file's variable one cell from
  the start (T255). D109's name in every walk, and **a part of it, the
  scalars references reach** (`CELLS` in checker.ts). **Nothing of
  13c's scope is left undone.**
- **The tree**: `sderef` (`head`), its own kind, so that every place
  that does not know it treats it as an opaque scalar value; `ref` has
  a `var` for `of`. The resolver adds a taken scalar to `taken`, and
  refuses one that is read-only. In the code generator a declaration in
  `taken` that is no array lives in a cell (`inCell`): `variable` gives
  `RT_CELL(slot)`, a place as a slot is, so every use reads or writes
  through it; `slotOf` is the slot itself, which `my` (a new cell,
  `rt_cell_wrap`), a parameter, a `catch` and the file's start fill.
  `genCell` is `genChain` with a last link that is a scalar (`hash` 2
  in the runtime's calls), and its cell kept for no freeze.
- **The runtime** (`runtime/ref.c`): `RT_TAG_CELL`, an array's block
  holding one value, which the collector walks as it walks an array, and
  `RT_TAG_SREF`, its reference; `rt_cell_wrap`, `rt_sref`, and `RT_CELL`
  in rt.h; `rt_deref`, `rt_vivify`, `rt_elem_hop` and `rt_helem_hop` take
  2 for a scalar. A cell's one value never moves, so a pointer to it is
  good as a slot's is: a sub is handed `&RT_CELL(f[n])` for a taken
  variable, and reads it late, as perl reads the scalar.
- **Builder's defaults** (none of them a decision; each the simplest
  answer that cannot be WRONG; Stevan accepted them, 2026-11-27, and
  they stand as decided): **nothing may follow the scalar through a
  reference**, `$r->$*->[0]`, `${ $r }->{k}`, `$r->$*->$*`, where perl
  goes on through the reference the scalar holds (`${ $r->$* }` says the
  last); `\` before `->$*` or `${ }` is refused; the scalar through a
  reference is read where it stands, into a temporary, as an element
  through one is, and named in every walk whether or not a scalar
  variable would be (so `$$r + ($x = 5)` is refused, where `$x + ($$r =
  5)` is 10 as in perl, T346); **D77 for a loop over the scalar through
  a reference, or over a scalar whose reference is taken, refuses a
  store to any scalar a reference reaches**, by name, through a
  reference, or in a sub the block calls, and allows a store through an
  element or a whole container, which can change no scalar (no element
  has a reference of its own, D110); the cell is frozen by nothing, and
  D77 does the freeze's work; **a store by name to a sub's own scalar
  changes nothing a reference reached before the call** (it is a new
  cell at every call), so a sub that only fills its own `my $c` before
  `return \$c` may be called beside a read through a reference (an
  array keeps 13a's rule); T230's rule reads the head of `${ ... } = `
  as its index (T348: perl does join late there); `chomp` and `chop`
  stay a named variable's (D130).
- **What the build found**: T346 (the scalar through a reference is read
  late, as the variable it is), T347 (a loop walks the scalar under
  every name), T348 (T230 through `${ }`), T349 (T249's, for a scalar in
  a list assignment), T350 (what makes in silence and what dies, for a
  scalar). 27 rows of `briefs/claims.py`. And T351, by the coordinator
  on Stevan's Mac: a reference as a count is an address, a few billion
  there, so 13a's 1872 and 1874 asked perl for gigabytes; they ask for
  nothing now (D46), in a commit of their own.
- **Tests**: 2200 to 2203 from `t/models/sref.py` (a taken scalar is a
  Python `Cell`, and a reference the cell itself; the model writes a
  `show` sub that prints `\` before what a reference to a scalar holds),
  on which perl agreed the first time but for the model's own slip (a
  name made twice); 2204 by hand with perl's answers (the orders, a
  variable read late through its cell, `chomp`, a default, a file's
  variable stepped by a sub); 2205, a chain of a million cells under the
  stress knob, and 2206, cycles of cells dropped under a cap of 8 MB;
  2220 to 2270, 51 programs that fault once: every read through undef
  (a variable, an element, a key, a hop, a call, `defined`, a loop's
  list, an argument), the wrong kind both ways, every store that may not
  make, 18 operators and builtins given a reference to a scalar, `die`
  of one uncaught, the freeze of a container on the way; 2300 to 2348,
  49 refusals from a table by hand (`briefs/step13c-refusals.py`, each
  comment perl's own words, pasted by its `--perl`). 1924 is a fault
  test now, 1928 a `same` test; five refusals of other steps say their
  message's new words (583, 1910, 1914, 1933, 1934). Two unit tests more,
  the lexer's tokens and the runtime's cell (`runtime/tests/ref.c`).
  **1,950 golden tests, 158 unit tests, 1,094 statements about perl.**
- **Broken on purpose** (`briefs/step13c-mutations.py`): 62 of 70 caught the first
  time, the first 20 of them breakages of the runtime and the rest of
  every pass of the compiler; one of the runtime's (a cell tagged as an
  array) is seen by the runtime's own tests alone, which is as it
  should be: nothing in the language reads the tag of a cell. Of the
  eight it missed, two were lines nothing read, `chains.fill` for the
  scalar through a reference in the resolver and `addId`'s adding the
  scalars references reach, and both lines went; six were holes, closed
  by two lines of 2204 (a value ends after `->$*` and a step; brackets
  round the scalar through a reference make a list assignment) and four
  refusals, 2345 to 2348, **three of which would have been WRONGs
  without their rules**: an assignment to the scalar through a reference
  as an earlier part of a list, which perl reads late as the scalar
  itself (`77`); a list assignment through one in a sub a later part
  calls (`51`); and a store that makes the very scalar the right side
  is (`$x->[0] = $r->$*`, where perl stores `$x` in itself).
- **The census**: of the 40 probes that waited for 13c, **13 print what
  perl prints**, 11 are refused by design for D110 (`\(@a)`, `\` before
  a loop's variable or `$_`, `\$a[0]`), 7 for D19 (`our`), 3 for D108 (a
  subscript after `${$r}`), 2 for D114 (`${x}`), one each for D17
  (`$_[0]`) and D55 (`my $a`), one waits for 13d and one is open; 3 open
  probes moved to D108 by the `$$$` message. 28 moved to `by-design/`.
  No probe left SAME, and none is WRONG. **1,191 SAME, 172 LOUD, 1,484
  REFUSED (697 for a later step, 787 open), 4 UNJUDGED, of 2,851 run**,
  and 2,729 by design.
- **What 13d needs**: the lexer's string pieces have no chain, no whole
  container and no scalar through a reference; `"${ $r }"` is refused
  today by 11a's rule for a name in braces, and `"$r->$*"` by 13d's own.
  A taken scalar in a string is already read through its cell, as every
  `variable` is.

#### 13d, as built

**Built** (2026-11-27, by Fable 5.2, alone under Stevan's standing
instruction): references in a string, and with it step 13. **The Size
line**, large, is the whole step's; 13d alone is a small sub-step for
this model by the workbench's `docs/MODELS.md` (the lexer and a few
lines of the parser and the code generator, nothing in the runtime),
and it took one session, most of it the evidence.

- **What is in**: in double quotes, `qq` and a heredoc, after a scalar
  variable or an element of a named array or hash, **a chain**, each
  subscript after an arrow or hard after the one before it,
  `"$r->[0]"`, `"$r->{k}"`, `"$a[0][1]"`, `"$h{a}{b}"`,
  `"$r->[$i]->{$k}[2]"`, each index one D91 allows and each key one D99
  does; after it, if it comes, **one postfix form**, `->@*` (joined with
  one space), `->$#*`, `->$*`, `->@[...]` (the indexes of an array's
  slice in a string); and **the braces**, `"@{ CHAIN }"`, `"$#{ CHAIN
  }"`, `"${ CHAIN }"`, CHAIN a scalar variable with its subscripts or
  without, hard together, blanks round it. Each piece is the node it is
  outside a string, so D107's faults, D48's and D112's hold inside one
  with nothing new; the string is made where it stands (T235), so it
  names nothing for D76, D77 and D57, and a chain in it freezes nothing
  in a binder's list (the resolver's `quoted`, ready since 13a). T230's
  rule sees a chain in an interpolated string as reading what references
  reach, as 13a's code already had it. **Refused**: a subscript after a
  postfix form or the braces (D114, T253); an arrow before `@` or `$`
  that is no postfix form (T354); a hash's slice through a reference,
  `"$r->@{...}"` (D99, D111); `"$$r"`, `"@$r"`, `"$#$r"`, `"$$r[0]"`
  (D108); code, `"@{[ ... ]}"`, `"${\ ... }"`, and anything else in the
  braces (D111); `qq<...>` holding an arrow, which perl does not compile
  (T352). **Nothing of 13d's scope is left undone, and step 13 is
  done.**
- **The tree and the passes**: the lexer's string pieces gain `chain`
  (`head`, `index` or `key`), `deref` (`head`, `last`), `sderef` and
  `dslice`, each a piece with a head; `scalar` reads a scalar variable
  and what perl takes with it, `key` a key, `ends` refuses what may not
  follow a postfix form or braces. The parser maps each to `chain`,
  `deref`, `sderef` and `slice` with a `deref`; the code generator joins
  a whole array through a reference as it joins `@a`. **The runtime
  gained nothing.**
- **Builder's defaults** (none of them a decision; each the simplest
  answer that cannot be WRONG; Stevan accepted them, 2026-11-27, and
  they stand as decided): **`::` after
  a chain, a postfix form or the braces is text**, as perl has it, and
  after an array's element stays refused (11a's, D92); an arrow before
  `@` or `$` that is not `->@*`, `->$#*`, `->$*` or `->@[` is refused,
  where perl takes the arrow as text and then a variable (`"$r->[0]->@x"`
  is `1->2`); `->%*`, `->&*` and the rest are text to perl and here (a
  reference before them is D112's fault); **in the braces only a scalar
  variable and its subscripts, hard together**, blanks before and after
  (spaces, on one line), no postfix form, no call, no blank between a
  variable and its subscript (code to perl, where `@{$r [0]}` is an
  element of `@r`); a slice through a reference in a string takes its
  indexes as an array's slice in a string does, ranges and a comma after
  the last; the scalar through a reference ends the chain, as in code
  (13c's default); the hash's slice through a reference is refused, as
  D111 said, though perl does not warn of it.
- **The evidence** (`briefs/step13d-review/`, after the method of 11a's
  review): `strings.py` makes strings of four kinds and holds every one
  the compiler takes to perl, each printed in a block of its own that
  declares the program's data again (perl makes what a read goes through,
  in silence, and a later string would see it): **valid**, every chain
  that reaches something in the data, written every way, with what may
  follow it, 25,534 strings, all 15,029 taken run; **exhaustive**, heads
  and links of every kind two deep with suffixes, 116,675 strings;
  **braces**, 217,992; **random**, 30,000 over an alphabet of pieces; of
  the last three, 12,000 taken run each. **Nothing differs**: 8,080
  strings print what perl prints; every string perl warns of, dies at or
  prints an address for (34,185 and 3,200) that was compiled alone, 3,501
  of them, faults; and the 468 that fault where perl prints in silence
  are all D107's, a last index or a whole container through what is not
  there, which perl makes (T353). Of the strings the compiler refuses,
  perl runs about one in twenty of those asked in silence, by the rules
  above (`outputs.txt`).
- **What the build found**: T352 (`qq<$q->{k}>`: the arrow's `>` ends
  the string, to perl), T353 (a last index through undef in a string
  makes the array, in silence), T354 (an arrow and a variable are text
  and the variable; a slice through a reference reads on, a postfix form
  does not). 37 rows of `briefs/claims13d.py`, which `claims.py` reads.
- **Tests**: 2400 to 2403 from `t/models/qref.py` (the model's own data,
  every chain to a value four deep, every array to its whole, last index
  and slices, `qq` and heredocs, and strings made where they stand beside
  stores through what they read, a loop and a `map` over them), on which
  perl agreed the first time but for the model's own `qq<...>`, which was
  T352; 2420 to 2458, 39 programs that fault once: every read through
  undef or what is not there in a string, the wrong kind, an undef or a
  reference made a string, in `qq` and a heredoc, the second of two
  pieces; 2500 to 2555, 56 refusals from a table by hand
  (`briefs/step13d-refusals.py`, each comment perl's own words, pasted by
  its `--perl`). Old tests moved: 1960 to 1963 and 3833 to 3835 are
  `same` tests now; 1375, 1376, 1383, 1385, 1388 to 1392 and 1755 to 1757
  fault, as perl dies; 1371 to 1374, 1384, 1393 and 2635 say their new
  words. One unit test more, the lexer's pieces. **2,049 golden tests,
  159 unit tests, 1,131 statements about perl.**
- **Broken on purpose** (`briefs/step13d-mutations.py`, the compiler
  alone): 35 of 39 caught the first time. Of the four: a line nothing
  read (a bracket hard after a variable, which its array's element had
  taken first), which went; two that the refusals of 11a's and 12b's
  strings catch, which the script now runs too, and of which one, a key
  with more after its word, had no test of 13d's, now 2537 and 2538;
  and one nothing in the language can see (a last index joined as a list
  of one is the number made a string all the same).
- **The census** (`make census`, sorted): of the 85 probes that waited
  for 13d, **22 print what perl prints**, none faults, 44 are refused by
  design for D108 (`"@$r"`, `"$$r{k}"` in a string), 11 for D111 (code
  in a string, `"@{[ ... ]}"`), 2 for D19 and one each for D17, D78 and
  D99, all 60 moved to `by-design/`; one waits for step 19 and 2 are
  open (`length` and `shift` with no argument). No probe left SAME, and
  none is WRONG. **1,213 SAME, 172 LOUD, 1,402 REFUSED (613 for a later
  step, 789 open), 4 UNJUDGED, of 2,791 run**, and 2,789 by design.

### 14. Closures (done)

Referee: perl. Size: large.

**Proposed 2026-11-27, by Fable 5.2, under Stevan's standing
instruction of the night before ("do not ask me questions, I will
only agree with your recommendations anyway"): each question is
answered with its recommendation, as D160 to D165, his to overturn;
D166 is what its review changed.**
It was `briefs/step14-proposal.md` until step 13 was built, and its
builder moved it here; its claims, and the review's, are
`briefs/claims14.py`, which `claims.py` reads (38 programs, each run
under perl 5.42.0 when they were written and again when they were
moved, 2026-11-27: all hold). The outline it
replaces said: anonymous subs, captured variables, `my sub`,
`__SUB__`, calling through a reference, `state`; a captured variable
lives in a cell on the heap; decides a closure over a `foreach`
variable (D17, T11). About 100 programs were run.

**The census**: 185 of the refused probes have an anonymous sub and
185 a call through a reference; 5 take `\&name`, 3 use `state`, none
`my sub` or `__SUB__`. Most also need references (step 13).

#### The picture

**An anonymous sub is a value: its code, and the variables it uses
from outside.** Step 13c gave a variable whose reference is taken a
cell on the heap; a variable an anonymous sub uses from an enclosing
sub or block is the same thing, and the sub's value holds the cell.
An array or a hash is already a block on the heap, and the sub's
value holds that. So the runtime gains one kind of value (a block
with a C function and a row of what was captured) and one call.

What is new for the rules is that **a call through a reference does
not know its sub**. Everything the compiler works out by a sub's
name (what it can change, for D69, D76, D77 and D109; whether it
gives a list, for D18) has to be answered without one. The world is
closed (D20), so the answer exists: **such a call is, to every walk,
a call of any sub a reference can be to** (D163).

#### The language at step 14

- **`sub (PARAMETERS) { ... }`** and **`sub { ... }`** where a value
  may begin: a sub with no name, by step 8's rules for a body
  (signature, defaults, `return`, the value of a last statement,
  D105 for no signature). It may stand anywhere: in a sub, a block,
  a loop, another anonymous sub, a list, a hash's value. A statement
  may not begin with it.
- **It may use every variable in scope where it is written**, and
  uses the variable, not its value (the same `$x`, read when the sub
  runs and stored to if the sub stores): `my $x = 1; my $f = sub {
  $x }; $x = 2;` and `$f->()` is 2. A `my` reached again is a new
  variable (step 13c), so each closure made in a loop or in a call
  has its own.
- **`EXPR->(ARGUMENTS)`** calls it, by the rules of a call with
  brackets: a wrong count is a fault after the arguments have run,
  perl's context is handed on, an array among the arguments
  flattens. The arrow may be left out after a subscript or a call's
  brackets: `$h{add}(1, 2)`, `$f->(1)(2)`. `$f(1)` is not Perl.
  Calling undef is `undef where a reference is wanted`; anything
  else that is not a sub's reference, `not a reference to a sub`.
- **`\&name`** is a reference to a named sub of the program; `\&`
  before a name the program does not have is refused.
- **`__SUB__`** inside an anonymous sub is that sub's own value,
  for recursion without a cycle through a variable.
- **As a value** it is step 13's reference (D112): true, defined,
  `==` and `!=` to another, `ref` gives `CODE`, and a fault as a
  number or a string. **`sub` gives a new value each time it is
  reached if it uses any variable declared outside it, the file's
  too, and one value for the whole run otherwise**, which is what
  perl's `==` shows (D161).
- **A closure over a `foreach` variable** (D162, T11): the sub gets
  the variable's value in a cell of its own, and **every array and
  hash the loop froze stays frozen for good from the moment the sub
  is made**: `an array was changed while a foreach is over it` if
  the program ever stores to one again. To perl the variable is the
  element, so the sub would see a later store; with the store a
  fault, a copy cannot be told from it. A loop whose list names a
  scalar variable directly (`for my $x ($p, $q)`) may not have its
  variable captured: a scalar has no freeze. **`$_`, `$a` and `$b`
  are not seen inside an anonymous sub** written in their block: to
  perl they are globals read when the sub runs (T15's kin).
- **Refused** (D165): `&$f(...)`, `&{$f}(...)`, `->&*` (D21);
  `sort $f LIST` (step 10's rule); `last` and `next` to a loop
  outside the anonymous sub (perl warns `Exiting subroutine`); a
  prototype or an attribute; `wantarray`, `@_` (D17, D18); a named
  sub inside a block stays refused (T31). **Not built at this
  step**: `state` and `my sub` (three probes and none); they stay
  Later, to be proposed when something wants them.

#### What perl does that the obvious build gets wrong

- **A closure sees the variable, not a copy**, and two closures
  over one variable share it; one made in a loop over `my $j`
  inside the block has its own each time round, and one over a
  C-style `for`'s variable shares the one variable (`3,3,3`).
- **A closure over a `foreach` variable sees a later store to the
  array** (T11), through `values` too; not through `keys`, a range
  or a literal list.
- **`sub { $_ }` in a `map` or a `for` reads `$_` when it is
  called**: undef, later.
- **Identity**: `sub { 1 }` in a loop is one value every time
  round; `sub { $g }`, with `$g` the file's, a new one.
- **A sub called through a reference still reads its arguments
  late** and still returns by the caller's context: `my $c =
  $f->();` with `return (1, 2, 3)` is D18's fault.
- **`$total + $step->()`** sees what `$step` did to `$total`
  (D14), and `($x, $bump->())` has the new `$x`: D76's refusal,
  which needs D163 to see it.
- **`last` inside an anonymous sub leaves the caller's loop**, with
  a warning.

#### The decisions, each the recommendation

- **D160: one step, closures and calls through a reference; `state`
  and `my sub` not built.** Rejected: all four now (two features no
  probe needs, each with rules of its own: `state` is one variable
  per closure value, and a `my sub` cannot call itself by name).
- **D161: a captured scalar lives in a cell, a captured array or
  hash is held by its block, and a closure's value is its code and
  that row. New each time it is reached if it uses any outside
  variable, else one value.** Rejected: copying values in (WRONG
  at once); a fault on `==` between two sub references (perl's
  answer is fixed, so it is followed, D14).
- **D162: a closure over a `foreach` variable takes a copy, and
  what the loop froze stays frozen for good.** Rejected: refusing
  it (the outline's "too common an idiom"; `my $y = $x;` first
  still works and freezes nothing); perl's alias (an element would
  have to be a cell); freezing until the closure is collected (the
  moment would depend on the collector).
- **D163: a call through a reference is a call of any sub a
  reference can be to**: every anonymous sub, and every named sub
  that has a `\&name` somewhere. Its changes are the union of
  theirs; it may give a list if any of them may. Rejected:
  following the values (no types yet); refusing such a call inside
  an expression.
- **D164: calling what is not a sub's reference is a fault**, by
  D107's two messages.
- **D165: the refusals above.**

#### Tests

A model, `t/models/clo.py`, with cells written out by hand (Python's
own closures bind late and would hide the loop cases): counters,
shared variables, closures in each kind of loop, nested closures,
dispatch tables, recursion both ways, context, defaults; the oracle
check holds perl to it. A fault test each for a wrong count, undef
called, a non-sub called, the list-where-one-value fault through a
reference, and the frozen-for-good array (by `push`, by a store, by
assignment; through `values`; not through `keys`). Refusals from a
table by hand. The collector: a closure that is the only thing
holding its cell, under the stress knob; a cycle of a closure and
its own variable, dropped under the cap.

#### How it moves the other files

`SURFACE.md`: anonymous subs, closures, `->( )`, `\&name` and
`__SUB__` to In; `my sub` and `state` stay Later; `&$f()` is Cut
already. `DIFFERENCES.md` gains: an array stays frozen after a
closure took its loop's variable (a guess: accident, rarely); `$_`
is not seen in an anonymous sub (habit, sometimes); D163's wider
refusals (a guess: medium, sometimes); no `state` yet. The census:
its step-14 rows go, and the account says what moved.

#### What the review found

An adversarial review (2026-11-27, a reader who did not write this,
with perl; `briefs/step14-review/`, 325 programs) found **five ways
to be WRONG**, one shape perl refuses, and six gaps. **D166** is what
is done about each, the builder's defaults under the same standing
instruction. Where this section and the text above differ, this
section is right. All 27 claims held.

- **perl works out the sub to call after the arguments** (T370):
  `fn()->(arg());` runs `arg` and then `fn`; `$fs[$i]->($i = 1)`
  calls `$fs[1]`; `$f->(($f = $g) ? 1 : 0)` calls `$g`. **So a call
  through a reference is generated as its arguments, then the whole
  of what stands before the arrow (variable, subscripts, inner
  calls), then the check that it is a sub, then the call; and in
  every walk what stands before the arrow is the last part of its
  call.** Arguments that are variables stay places until the sub
  copies them (`mk()->($x)` sees what `mk` did to `$x`). The value
  called sits in a slot for the whole call, so that a closure which
  drops the last reference to itself as it runs is not collected
  under it.
- **A loop's variable can be a scalar through more than its name**
  (T371): through `? :`, `||`, `&&`, `//`, brackets, a unary plus,
  `scalar()`, an assignment, `++$p`, `grep`, `sort`, `reverse`, a
  list slice, `(...) x N`, `->$*` and `${ }`, and an inner loop's
  variable through `grep { 1 } $x`. **The capture is refused when
  the loop's list names any scalar variable anywhere (D77's set, an
  outer loop's variable and a parameter among them), or reads
  through a reference to a scalar.**
- **A captured loop variable is still the loop's variable** (T372):
  read-only in every sub written inside the loop (to perl a store
  from the closure lands in the array), and a store through it that
  would make a hop is T250's fault.
- **A list assignment as a sub's last statement** (T257) gave undef
  in the compiler as it stood, where D78 says it has no value: a
  WRONG since step 9, fixed with step 13a.
- **`\&name->()` is `\(&name->())` to perl** (T373), and
  `\&name(1)` a call: `\&name` is refused before `->`, `(`, `[`
  or `{`; `(\&name)->(...)` says it.
- **`name()()` and `(EXPR)(...)` do not compile** (T374): the arrow
  may be left out only after a subscript, or after the brackets of
  a call through a reference.
- **`__SUB__`** is refused outside an anonymous sub (at the top
  level perl gives undef, in a named sub that sub); in a `map`,
  `grep` or `sort` block inside one it is that sub.
- **"Uses a variable from outside" counts uses inside nested
  anonymous subs** (T375): `sub { sub { $g } }` is new each time.
- **A parameter is a cell before its defaults run** when a default's
  closure uses it (`sub g($x, $f = sub { $x }) { $x = 9; return
  $f->() }` is 9).
- **`my $f = sub { $f->() };` does not compile** (T376; D55 has it:
  a variable is seen from the next statement): the message says to
  write `my $f; $f = sub { ... };` or `__SUB__`.
- The fault for a list where one value is wanted names an anonymous
  sub as `an anonymous sub`.
- **What stood**: D161's sharing (39 programs: every kind of loop
  and block, recursion, parameters, arrays reached again, the
  file's variables before their `my`); D162 outside the two points
  above (freezing for good never changes what is printed before the
  fault); D163's union, given the order above; D165 and the parsing
  (108 programs).

#### 14, as built

**Built** (2026-11-27, by Fable 5.2, alone under Stevan's standing
instruction), in one step, as D160 has it. **The Size line**, large,
matches the workbench's `docs/MODELS.md` for this model: every pass of the
compiler and a piece of the runtime, and it took one session.

- **What is in**: `sub (PARAMETERS) { ... }` and `sub { ... }` where a
  value may begin, a statement too; `EXPR->(ARGUMENTS)`, the arrow left
  out after a subscript or the brackets of another such call, `[` after
  those brackets taken as a subscript; `\&name`; `__SUB__`; closures,
  each scalar a sub uses from an outer function living in a cell (13c's),
  each array and hash held by its block, new each time its `my` is
  reached; D161's identity (one value for the run when nothing from
  outside is used, nested subs counted, T375); D162's copy of a loop's
  variable, a new cell each time round, and the freeze for good of what
  the loop froze, the arrays it names and the containers a chain in its
  list went through; T371's refusal; T372's read-only variable in every
  sub written in the loop, its defaults too; D163 in every walk (D69,
  D76, D77, D57, T230's rule, D18's shapes, the arguments built as one
  list); D164's faults; D165's refusals; D166's orders (the arguments,
  then what stands before the arrow, then `rt_code`, then the call, the
  reference kept in a temporary for the whole call). **Not built, as
  D160 decided**: `state` and `my sub`, both refused, Later.
- **The tree**: `anonsub` (a `Sub` with `anon`), `callref` (`head`,
  `args`), `subref`, `cursub`. **The resolver** numbers a sub with no name
  after the named ones as it meets it (`anonOf`), reads it as a function
  of its own in the scopes it is written in, less `$_`, `$a` and `$b`
  (`hidden`), with a wall for `last` and `next`; `seen` gives each
  declaration of another function to every sub with no name between the
  two (`captures`, `captured`, `capturedAt`), a file variable to none
  (every function reaches it through the context), and marks each such
  sub as using something from outside (D161). What has one value for the
  run gets a file variable's slot (`constants`); `targets` is D163's list;
  `loopVars` each `foreach` variable's loop. **The checker**: `parts` of a
  call through a reference are its arguments and then its head;
  `calleeChanges` and `calleeDefaults` are the union over `targets`;
  `changedBy` counts a store to whatever a function does not own (a file
  variable, or what a sub with no name captured), and a call through a
  reference as a call of every target. **The code generator**: every
  sub is one C type, `rt_code_fn`, handed `self`, the slot holding the
  reference it was called through (NULL for a call by name); a capture is
  `RT_CAPTURES(self)[k]`, read through the slot each time (a sub that
  drops the last other reference to itself as it runs is kept by the
  slot, 3409); `slotOfId` is the one place a declaration's slot is
  worked out. **The generated code calls the function a reference
  holds: the runtime still calls no generated code** (D83), a call
  through a reference is a C call counted by `rt_enter` against the
  limit on depth (D68), and a `die` through one unwinds as through any
  other (3408).
- **The runtime** (`runtime/ref.c`, rt.h): `RT_TAG_CODE`, a block whose
  first item is the function (`RT_TAG_FN`, which the collector skips and
  no program sees) and then the captures; `rt_code_new` (one
  allocation), `rt_code_capture`, `rt_code` (D164), `RT_CODE_FN`,
  `RT_CAPTURES`; `rt_freeze_forever` and `rt_freeze_all_forever`, a bit
  of the freeze count (`FROZEN_FOREVER`) that `rt_thaw` and a `die` never
  take; `rt_ref_tag` in rt.h, the one list of the references, which
  `to_str`, `numeric`, the truth, `a_scalar`, `==`, `die` and `chomp`
  read. `ref` gives `CODE`.
- **Builder's defaults** (none of them a decision; each the simplest
  answer that cannot be WRONG; Stevan accepted them, 2026-11-27, and
  they stand as decided): **a statement
  may begin with a sub with no name**, which the proposal's text refused
  and T367's `sub ($x) { sub ($y) { ... } }` needs (perl takes it); `sub
  { ... };` alone is refused as a statement with only a value; **a blank
  before a call's bracket**, `$h{f} (1)`, **and `{` hard after one**,
  `$g->(){a}`, are refused where perl takes both (`->{a}` says the
  second); `$f(...)` has a message of its own; `->&name` is step 17's,
  `&` after a value the bitwise operator, step 22's; `\&` of a word that
  is not one of the program's subs is refused, and so is `defined &name`
  (D21); **a loop's list with a scalar variable anywhere refuses the
  capture of its variable, a lone range with a scalar end too**
  (`for my $i (1 .. $n)`), where perl's own copy is exact (D166 as
  written; the cheapest of the step's refusals to give back); the fault
  of the freeze for good is the loop's own message; **D163's targets are
  every sub with no name in the program**, stored anywhere or not; a
  file variable is never captured; the oracle's reading rule takes a
  hash parameter of a sub with no name as it takes a named sub's
  (fixtures both ways in `t/checks/`).
- **What the build found**: nothing new of perl's; the proposal's 38
  claims all held (`briefs/claims14.py`). One thing of the proposal's own
  was wrong, the sentence that a statement may not begin with a sub with
  no name, which its review's T367 contradicts: perl takes it, and so
  does the build.
- **Tests**: 3400 to 3403 from `t/models/clo.py` (every variable a
  closure uses a `Cell` written out by hand, a closure a Python function
  handed its cells when it is made), on which perl agreed under all eight
  seeds once the model's own program was mended in two places (a `say`
  that named `$x` before a call through a reference, D163's refusal; a
  hash parameter, the reading rule); 3404 and 3410 by hand with perl's
  answers (the orders, `__SUB__` in a `map`, `\&name` before the sub,
  closures over a catch's variable and a slurpy parameter, placeholders,
  word operators after a sub's block and `__SUB__`, a call through a
  reference that gives a list among a call's arguments); 3405, a hundred
  thousand closures each the only holder of what it captured, under the
  stress knob; 3406, two hundred thousand closures in cycles dropped under
  a cap of 8 MB; 3407, an argument read late beside a call through a
  reference; 3408, a `die` through calls through references, caught, the
  loops' freezes and the sorts given back; 3409, a closure that drops
  itself, under a collection at every allocation; 3420 to 3475, 56
  programs that fault once (the count, D164's every shape, D107 through a
  sub's reference, D18's two faults naming `an anonymous sub`, the freeze
  for good by every change and through a reference, a sub and a nested
  closure, D112 at twenty operators and builtins and in `die` and `warn`,
  `recursion too deep` through a reference); 3500 to 3555, 56 refusals
  from a table by hand (`briefs/step14-refusals.py`, each comment perl's
  own words, pasted by its `--perl`); `runtime/tests/code.c`, the
  runtime's own: a reference made and called, a million closures in a
  chain, a cycle, `rt_code`'s faults, the freeze for good, D112. 999 is a
  `same` test now and 1926 a fault test. **2,172 golden tests, 160 unit
  tests, 1,169 statements about perl.**
- **Broken on purpose** (`briefs/step14-mutations.py`, the runtime and
  every pass of the compiler): 62 of 78 caught the first time. Thirteen
  were holes, closed by 3409 (the reference called kept in a slot), 3410
  (an anonymous signature's placeholders, the end of a value after a
  sub's block, after one with a signature and after `__SUB__`, a `return`
  in a sub in a `map`'s block, a sub in a loop's list naming what the
  block changes, a call through a reference that gives a list among a
  call's arguments and handed on by a named sub) and four refusals, 3552
  to 3555 (a sub with no name is checked as a sub; what stands before the
  arrow changes what an earlier part names; a named sub that calls
  through a reference; the defaults of any sub a reference can be to).
  Three nothing in the language can see, and are taken out of the script
  with a note: a file variable captured as well as reached through the
  context, the resolver reading the head before the arguments, and the
  order of a call's parts in `parts`.
- **The census** (`make census`, then `--sort`): of the 189 probes that
  waited for step 14, **87 print what perl prints**, 6 fault (the freeze,
  a closure that stores to the array its caller's loop is over), 58 are
  refused by design and moved to `by-design/` (15 for D19, 10 for D76,
  nine each for D17 and D21, six for D55, five for D13, one each for D16,
  D57, D92 and D108), 5 wait for steps 17 and 22, and 33 are open (most
  `shift` with no array and `scalar` without brackets). The D76 ten are
  D163's: a list whose later part calls a sub through a reference that
  changes what an earlier part names, perl printing what was stored
  later. No probe left SAME, and none is WRONG. **1,300 SAME, 178 LOUD,
  1,251 REFUSED (429 for a later step, 822 open), 4 UNJUDGED, of 2,733
  run**, and 2,847 by design.

### 15. `die`, `try`, `catch` (done)

Referee: perl. Size: large (the builder, Fable 5.2, agrees: the
language is small, the unwinding touches every way out of a block,
and the checks gain a kind).

**Proposed 2026-11-27, by Fable 5.2, while steps 13 and 14 are built
in another tree and step 16 in a third. Stevan, before it was
written: "do not ask me questions, I will only agree with your
recommendations anyway", so each question is answered with its
recommendation, as D140 to D149 (and D150, D151 from its review), his to overturn.** The outline this
replaces said: a `die` with a string (and perl's ` at FILE line N.`
when there's no newline, byte for byte) or with an object; `try` and
`catch`; an uncaught `die` (D12, tests of kind `dies`); `warn`, and
how a test of it is checked (D10); how unwinding is compiled;
`finally` and `defer`; `...`; that `return` inside `try` returns from
the sub; D13 confirmed with tests of what `try` does not catch; which
line a `die` reports, and a comment that changes it (T74). Traps:
T53, T65, T70, T74, and T300 to T315, found writing this; their rows
are in `briefs/claims.py`, all run under 5.42.0. About 260 programs
were run.

**Pulled ahead of 13 and 14**, so nothing here leans on references,
closures, classes or `sprintf`. The value a `die` throws is any value
in the runtime, so that a reference or an object drops in when those
steps merge; until then a `die` given one faults (D142).

**The census**: 19 probes wait for this step by their first refusal
(17 for `die`, one each for `warn` and `try`). Most of them use
`eval`, which D20 cut, so they will move to `by-design/`; perhaps
three come through. The language gains far more than the census
shows: `die "usage\n" unless ...` is how a program stops.

#### The picture

**A `die` is a value thrown to the nearest `try` that is open, or out
of the program.** Everything between is put back as it was when the
`try` began: the frames that were opened, the arrays and hashes that
loops froze, the sorts that were under way. A fault is not a `die`
(D13) and goes straight past every `try`.

The runtime already keeps everything a `die` must undo in the
context, as lists: the frames (D66), the sorts under way (step 10c).
The freezes are counts on the containers; they become a stack in the
context too, one entry a freeze. **So a `try` is three numbers and a
`setjmp`**: how many frames, sorts and freezes were open, and where
to come back to. A `die` gives back every freeze above the mark,
frees every sort above it, drops the frames, and `longjmp`s. Nothing
runs per call, and the generated code is changed only where a `try`
stands. What leaves a `try` by its own way, `return`, `last` and
`next`, closes it on the way out exactly as it gives back a loop's
freezes today: the code generator's list of what to do on every way
out gains one kind of entry.

#### The language at step 15

**15a. `die`, `try` and `catch`.**

- **`die LIST`** stops the program, or the `try` round it. Its
  message is the list's values joined with nothing between, each
  made a string as `.` makes one (an undef is D48's fault, a whole
  Num from 10^15 D36's). An empty message, from `die;`, `die "";`,
  `die false;` or an empty array, is `Died`. **If the message does not
  end in a newline, ` at FILE line N.` and a newline are added**, byte
  for byte as perl adds them (T300, T301): FILE is the path the
  program was compiled by, which is the path perl is given (D10), and
  N is the line the statement starts on (D34), which is perl's line
  in every shape run (T302): over several lines, in a test, in a
  `map`'s block, in a default.
- **An uncaught `die`** writes the message to stderr, after
  everything the program printed, and exits 255 (D12): a test of kind
  `dies`. The message is printed as `say` prints: a character past
  ASCII needs `use open` and a noncharacter is a fault (T307).
- **`die` is a list operator**, with brackets or without, and a value
  wherever a value may stand: `my $v = $h{$k} // die "no $k\n";`,
  `$ok ? $x : die("bad")`, an argument. It is a statement too, and
  takes an `if` or an `unless`. **It is never tested and never the left
  operand of an operator** (D146): perl warns `Possible precedence
  issue with control flow operator` of `die(...) . "x"`, `if (die
  ...)`, `STATEMENT if die ...` (T303). `$x or die ...;` as a
  statement is refused as every statement joined by a word operator
  is (D56): `die ... unless $x;` says it.
- **`try BLOCK catch ($e) BLOCK`**, a statement. The block runs; if a
  `die` reaches it, everything the block had open is put back and
  the catch block runs with `$e` holding what was thrown: the message,
  ` at FILE line N.` and all. `$e` is a new variable each time, seen
  in the catch block, which may assign it; a `my $e` inside the block
  is a second variable, as in perl (T310). `$a`, `$b` and `$_` are
  refused for it (D55). Either block may be empty. A `try` is no
  loop, and takes no label.
- **`return`, `last` and `next` in a `try` or a `catch` do what they
  do anywhere** (T304): `return` returns from the sub, and `last` and
  `next` go to their loop, in silence under perl 5.42. The `try` is
  closed on the way out.
- **A die in a `catch` goes to the `try` further out**, and `die $e`
  throws the message again unchanged, since it ends in a newline
  (T305). `try` nests.
- **What a `try` catches is a `die`, and nothing else** (D13): a
  fault, `division by zero` or `recursion too deep` or any other, goes
  past it and stops the program, where perl runs the `catch` (T306).
- **A sub that ends in a `try` has no value** (D18, T65): calling it
  for its value is the fault `f has no value`, unless every way
  through the `try` and the `catch` ends in a `return`. perl gives the
  value of the block's last statement.
- **`...`**, a statement alone, is `die "Unimplemented"` (T70, D145):
  `Unimplemented at FILE line N.`. perl refuses it anywhere else, with
  a modifier too.
- **What is put back** after a `die` is what the program could see
  as half done, and perl agrees with each (T308, T309): a list
  assignment, `@a = LIST`, `push`, `splice` and `%h = LIST` change
  nothing when their list dies; `@a = sort { ... } @a` leaves `@a` as
  it was; but `$h{k} .= f()` and `$a[3] += f()` have made the element
  before `f` dies (D80's order), as perl has.
- **A comment perl reads as a line directive is refused** (T74,
  D147): a line whose first character is `#`, then blanks, the word
  `line`, blanks and a digit. perl takes the line and file a `die`
  names from it (`# line 0` drops ` at FILE line N` altogether).
- **Refused**: `catch` with no variable (T53, perl refuses it too), a
  `try` with no `catch`, two `catch`es, `try` as a value (perl
  refuses each); `finally` and `defer` (D144: perl 5.42 warns that
  `finally` is experimental, and has no `defer` without a `use
  feature` the language doesn't take); `eval` stays cut (D20).

**15b. `warn` and stderr.**

- **`warn LIST`** writes a message to stderr made as a `die`'s is
  (`Warning: something's wrong` when it is empty), and the program
  goes on; its value is `true`. The same rules for printing past
  ASCII as `say`'s (T307).
- **`say STDERR LIST;` and `print STDERR LIST;`**: `say` and `print`
  to stderr. The word `STDERR`, a blank, and a list that is not in
  brackets of its own. No other handle, and no `{STDERR}`.
- **How a test of stderr is checked** (D148, D149): the golden tests
  keep stdout and stderr apart and compare stdout, then stderr, which
  is how the oracle has always written a `dies` test; a test whose
  program writes to stderr and ends normally is of a new kind,
  **`warns`**, whose `.expected` is perl's stdout, then its stderr,
  then the exit status if it is not 0. For `warns` and `dies` the
  check runs perl once more with every warning that does not come
  from the program's own `warn` marked, and fails the test if perl
  wrote one: that closes the hole "The checks themselves" left open
  for step 15 (a `dies` test in which perl also warns). A `fault`
  test's warnings must be the start of perl's stderr, as its stdout
  is of perl's stdout.

#### What perl does that the obvious build gets wrong

- **` at FILE line N.` is added when the message does not end in a
  newline**, which is not the same as "has no newline": `die
  "a\nb"` gets it (T301). An empty message is `Died`, from
  `die ""`, `die false` and an empty array (T300).
- **`return` in a `try` returns from the sub** (T304), which an
  `eval`-shaped build would get wrong; and so a `try` can't be one
  mechanism with the `die` that unwinds through it.
- **A `die` named first, or in brackets before an operator, warns**
  (T303), and the brackets after `die ` are all its arguments: `die
  ("a") . "b"` dies with `a`.
- **A `die` in a sort block leaves an in-place sort's array as it
  was** (T308): perl sorts a copy and stores it at the end, and so
  does this runtime.
- **`$h{k} .= f()` makes the key when `f` dies** (T309): D80's order,
  seen for the first time from inside a program that carries on.
- **`# line N "file"`** changes the file and line a `die` reports
  (T74); `# line 0` takes ` at ... line` away (T311).
- **The message goes to stderr by perl's layers** (T307): `é` is one
  byte without `use open`, and `☺` a warning.
- **perl's `$@` is empty in a `catch`** (T312): not in the language
  (D20), and nothing changes.

#### The decisions, each the recommendation

- **D140: two sub-steps**, 15a (`die`, `try`, `catch`, `...`, the
  unwinding, T74) and 15b (`warn`, stderr, the `warns` kind), each
  green and committed. Rejected: one step; `warn` left for a later
  step (it is the one thing a program can say on stderr, and the
  check's hole is this step's to close).
- **D141: unwinding is `setjmp` and `longjmp`**, a `try` recording
  how many frames, sorts and freezes are open and a `die` putting
  each back. It works because the runtime never calls generated code
  (D83) and everything a `die` must undo is in the context: the cost
  is at `try` alone, and nothing changes for a program with none.
  Rejected: **a test after every call** (a branch at every call in
  every program, and at each one a path out through every loop,
  `map`, `grep` and sort round it: the largest change the code
  generator could have, for a feature most programs use twice);
  C++'s exceptions or unwinding tables (the runtime is C, D3).
  `return`, `last` and `next` leave a `try` by a `goto`, closing it
  on the way, so they are not a `die` and need no `longjmp`. What it
  costs: a C local changed inside a `try` and read after a `die` is
  indeterminate to C, so the generated code keeps nothing there (the
  variables are frame slots, in memory, as they always were), and the
  thrown value is handed over in the context.
- **D142: what a `die` throws is a value**, a string today: the
  message as perl makes it, ` at FILE line N.` by D34's line. The
  runtime takes the list and makes the message, so that when
  references and objects merge (steps 13 and 17) a list of one
  reference can be thrown as itself, as perl throws it; **until
  then a `die` given a reference faults** (`a die with a reference:
  not in the language yet`). Rejected: making the message in the
  generated code (it would have to change when objects come).
- **D143: `try` and `catch` as perl 5.42 has them**, a statement,
  `catch ($e)` always (T53), `return`, `last` and `next` as anywhere
  (T304), a fault never caught (D13), and a sub that ends in one with
  no value (D18, T65). Rejected: `try` as a value (perl refuses it).
- **D144: `finally` and `defer` stay Later**, refused. perl 5.42
  warns of `finally` (experimental), so it would need a pragma D16
  doesn't have, and `defer` is not perl at all without `use feature
  'defer'`. Their use is cleanup, and memory is collected: revisit at
  step 21, with files. Rejected: taking `finally` under `no warnings
  'experimental::try'` (a second experimental pragma, for a block
  nothing yet needs).
- **D145: `...` is a statement, and a `die "Unimplemented"`**, as
  perl has it (T70). Rejected: refusing it (it costs one line).
- **D146: `die` is never tested and never a left operand**, a
  refusal; stricter than perl, which is silent for `(die ...) || 1`
  and `until (die ...)`, neither of which means anything. And `$x or
  die ...;` is refused as D56 has it. Rejected: allowing `or die` as a
  statement (a second spelling of `unless`; with files at step 21 it
  may be worth it, and it changes no program that compiles now).
- **D147: a line directive is refused** (T74). Rejected: agreeing
  (a second file name in a program, and every fault's line moved
  too); refusing only perl's exact shape (quotes, `line 0`, and
  where a directive inside a statement takes effect).
- **D148: the text of a `die` and a `warn` is perl's, byte for
  byte**, since a program can catch a message and print it on stdout;
  and stderr, which D12 left the language's own, is compared for a
  `dies` and a `warns` test. A fault's text stays the language's.
- **D149: the `warns` kind**, and stdout and stderr kept apart in
  the golden tests (stdout first, as `dies` has always been
  written). Rejected: allowing stderr in a `same` test (D10's
  empty-stderr rule is what makes a warning of perl's visible);
  `t/run.sh` going on mixing the two streams (the order would be the
  buffers', not the program's).

#### Tests

A model, `t/models/die.py`, in which Python's `try`/`except` is the
model of `try`/`catch`: programs that `die` at a depth through subs,
loops over arrays and hashes, `map`, `grep` and `sort` blocks, nested
`try`s, a `catch` that dies or throws again, `return`, `last` and
`next` out of a `try`, and then use what was frozen or opened, with
the output worked out by the model; the oracle check holds perl to
it. By hand: `dies` tests for each way a message is made and for an
uncaught `die` from a sub, a block and a `catch`; a fault test for
each fault, among them every fault going through a `try` (D13), an
undef in a `die`'s list, a character past ASCII in an uncaught
message without `use open`, and `recursion too deep` inside a `try`;
refusals from a table (`briefs/step15-refusals.py`). Every golden
test runs with a collection at every allocation and poison, so a
root that a `die` loses is `internal:` the first time; and a C test,
`runtime/tests/unwind.c`, unwinds through frames, freezes and a sort
by hand. 15b: `warns` tests from perl, and fixtures in `t/checks/`
for the new rule, each one failing in its own way.

#### How it moves the other files

`SURFACE.md`: `die`, `try`, `catch` and `...` to In (15); `warn`,
`print STDERR` and `say STDERR` to In (15b); `finally` and `defer`
stay Later, with D144; the line directive becomes Cut, D147.
`DIFFERENCES.md` gains rows: `finally` and `defer` (idiom, rarely,
errors); a fault is not caught by `try` (it is already said, D13; now
with a program); `die` tested or first (accident, rarely, errors);
`$x or die` as a statement (habit, sometimes, errors: a guess, until
files make it common); the line directive (accident, rarely,
layout); and "Errors" leaves "Decided, not built". The census: its
`later 15` rows go, and the account says where each probe went.

#### What the review found

An independent session was given this proposal and perl 5.42, and
nothing else of this tree, and asked for a program the proposal
would run, not fault, and print differently from perl. Its report
was handed back as text (the builder had no tool to give it the
tree, and saved its findings here and in `TRAPS.md`, T316 to T320;
the report itself is in that session's transcript). Three ways to
be WRONG, two gaps, and a list of what held; each is answered by
agreeing, faulting or refusing, as the working rules order:

1. **A `die` in a `while`'s or `until`'s test names the last
   statement the block ran**, not the loop's line, after the first
   time (T316, T124's kin). D34's line is the language's own for a
   fault, but a `die`'s line is in a message a program prints.
   **Refused** (D150), unless the message is written to end in a
   newline, when there is no line in it.
2. **A statement over several lines has a line of perl's lexer's
   choosing** (T317): one that begins with `(` or `@a`, or that has a
   word alone in a hash's braces anywhere in it, names a later line.
   **Refused** the same way (D150): a `die` or `warn` whose message
   is not written to end in a newline may not stand in a statement,
   a test, a loop's header or a default over more than one line.
   Only the innermost statement counts: a `die` in a block's own
   statement, a sub or a `map`'s block is judged by that statement.
3. **An uncaught `die` exits with perl's errno**, which a string read
   as a number or a `**` that underflows sets to ERANGE: exit 34
   (T319). **A fault** at the uncaught `die` after such an underflow
   (D151); D12's reason for not following `$!` was too narrow.
4. **A default names its parameter's line** (T318): the generated
   code already stores it; now tested.
5. **The line directive with no blank after `#`** is perl's too: the
   rule was written "blanks" and built as "any blanks, none
   included"; tested.
6. Stated now: `!die` and `-die`, which perl takes in silence, are
   not tests, and are in; every assigning operator makes its element
   before its right side dies, `//=` and `||=` too (claim
   `15-defined-or`); the faults for printing past ASCII are where the
   message is written, an uncaught `die` or a `warn`, and never a
   caught `$e`; `say STDERR ("x"), "y"` prints `xy` (T320), and
   brackets of its own after `STDERR` are refused; `die`'s arguments
   are a list, `map`, `grep`, `sort` and `reverse` in it (claim
   `15-list`); a sub that ends in `try` is idiomatic in 5.40 code, and
   `DIFFERENCES.md` gets a row for its fault.

What held, by the reviewer's runs: every message shape, numbers in
messages, the state after a caught `die` over every container
operation tried (an in-place sort over 11 lengths, 30 seeds and dies
at comparisons 0 to 40), `return`, `last` and `next` out of `try` and
`catch`, `$@` empty after a `try`, the exit status 255 otherwise,
`warn`'s value and messages.

#### 15, as built

Built 2026-11-27 by Fable 5.2, 15a and 15b together, in a tree of its
own while steps 13 and 14 were built in another and 16 in a third; all
of it as proposed and as the review amended it (D140 to D151).

**In the runtime**, `runtime/unwind.c`, included by rt.c as sort.c and
hash.c are. A `try` is an `rt_try` on the C stack of the function it is
in: `rt_try_begin` notes the newest frame, the depth, the newest sort
and how many freezes are held, and links it into the context; the
generated code `setjmp`s; `rt_try_end` unlinks it. `rt_throw` with no
`try` open writes the message (after `say`'s checks for what may be
printed) and exits 255, or faults after an underflow (D151, the
context's `underflowed`, set by the read of a string as a number and by
`**`); with one, it gives back every freeze above the mark (the count on
the container, and the entry on the context's new stack of freezes, which
`rt_freeze` and `rt_thaw` keep), frees every sort above it
(`sorts_release_to`, sort.c's one addition), puts the frames and the
depth back, unlinks the `try`, leaves the value in the context and
`longjmp`s. `rt_caught` hands it to the catch's variable before anything
can allocate. `rt_die` and `rt_warn` make perl's message of a list in one
allocation (`message`), and refuse a value that is not a scalar, for the
references and objects to come (D142). `rt_say_err_list` and
`rt_print_err_list` are `say STDERR` and `print STDERR`. rt.h gained the
`rt_try` struct, `<setjmp.h>`, five fields of the context and eight
functions; rt.c four one-line hooks. **What a merge with 13 and 14 must
see**: a new kind of value reaches `message` and faults until it is
decided what a `die` of a reference throws (D142); a new collector that
walks from the frames needs nothing, since nothing a `die` puts back is
a root but the frames, and the thrown value is in a slot before anything
allocates.

**In the compiler**: `die` and `warn` are list operators in the table
(`listop`), so every walk that knows `join` knows them; `try`, `catch`,
`...` and `STDERR` are rows of their own. The tree has one new statement,
`try` (its body, its variable as a `my`, its handler), and `say` and
`print` an `stderr` flag. The parser reads `try`, its one `catch`, `...`
alone, `STDERR`, and keeps a stack of **units** (a statement with its
modifier, a test, a loop's header, a default): each `die` and `warn` is
noted in the innermost, and one whose message is not written to end in a
newline is refused in a unit over more than one line, or anywhere in a
`while`'s or an `until`'s test (D150). The resolver gives the catch's
variable a scope round the catch's block; the checker refuses a `die`
tested or first (D146) and walks a `try`'s blocks in all four of its
walks; `shapes.ts` finds a `return` in a `try`. The code generator writes
a `try` as above, and puts an entry in the list of what every way out
does (`open`, which held a loop's thaws), so that `return`, `last` and
`next` close the `try` they leave, exactly as they give back a loop's
freezes: an entry no loop's number matches. The lexer refuses a line
directive (D147) and lets `...` through where a value may begin.

**The checks**: `t/run.sh` keeps stdout and stderr apart and prints
stdout first; the `warns` kind (D149); for `dies` and `warns`, a run of
perl with `t/oracle/Warned.pm`, which overrides `warn` and marks every
other warning, closes the hole "The checks themselves" kept for this
step; a fault test's stderr before the fault must be the start of
perl's. Eight fixtures in `t/checks/`, 63 in all. The census judges a
`die` and a `warn` by perl's stderr too (six more of its own tests, 39).

**Tests**: 3000 to 3004 by hand, from perl; 3010 to 3016 from
`t/models/die.py`, in which Python's `try` is the model; 3050 to 3065
`dies`, from perl; 3080 to 3095 faults by hand, every fault of the step
and five that go through a `try` (D13); 3100 to 3148 refusals from
`briefs/step15-refusals.py`; 3200 to 3203 `warns`, from perl; and
`runtime/tests/unwind.c`, which unwinds through frames, freezes and a
sort by hand, under stress and poison. 1,350 golden tests and 149 unit
tests in all; 941 statements about perl. 008's expected moved: its `#
line 1` is now refused before its `#!` line is.

**Broken on purpose** (`briefs/step15-mutations.py`): 52 of 58 caught
the first time. Five holes closed: a message whose last value is empty
(3016), a `try` that ends with no `die` left open (3004), what is in a
`try`'s blocks unchecked (3146, 3147), D69 blind inside a `try` (3148),
and a `return` of a list in a `try` not making its sub one that gives
lists (3004). One cannot be seen: which of two entries for the same
container a thaw takes from the stack of freezes, since the entries are
the same pointer.

**What was left out, on purpose**: `finally` and `defer` (D144), `eval`
(D20), `$@`, a `die` of a reference or an object (steps 13 and 17), any
handle but `STDERR`, `exit` (step 21), and `X or die` as a statement
(D146), which step 21 may want with `open`.

**The census** (`make census`, rerun): of the 19 probes that waited for step 15, 17 use `eval`, which D20 cut, and moved to `by-design/` (2,334 there now, with the one below); `warn` alone came through (`io8`), and one that printed to `STDERR` (`bl-h2`), which had waited for step 21; `rl-q5`, the one probe with a `try`, is refused for its `no warnings;`. One probe with a `# line` directive is refused by design now (D147). **1,021 SAME, 124 LOUD, 1 UNJUDGED, no WRONG**, and no probe left SAME.

#### 15 merged with 13a

Merged 2026-11-27 into the tree that had built 13a. The code merged
without a conflict of meaning: the lexer's arrow and backslash and its
`...` sit one after the other; rt.c includes `ref.c` and `unwind.c`;
13a's `rt_freeze_all` and `rt_thaw_all` go through `rt_freeze` and
`rt_thaw`, so a `die` gives back what a chain in a loop's list froze.
**A `die` of a reference is in** (D142's note): one value that is a
reference is thrown as itself, as `pp_die` throws a list of one, and a
`catch` gets the container; uncaught, and among several values or in a
`warn`, it is D112's fault, where perl writes an address. D109's walk
sees a store through a reference in a `try` or a `catch` of a sub it
calls (3809, 3810). Tests 3800 to 3810.

### 16. Strings, the rest

Referee: perl. Size: large.

(Interpolation went to step 11a: D90.) `q`, `qq`, `qw`, heredocs, `sprintf` and `printf`, the
remaining string builtins. Decides: exactly which shapes interpolate
(perl guesses at `"$x[1]"`, `"$h{a}"`, `"@name"` and an email address;
D21 says refuse what it has to guess). Traps: T9, T22, T23.

**Proposed 2026-11-27, by Fable 5.2, working alone overnight in a
worktree of its own while another session builds steps 13 to 15 in
the main tree; pulled ahead of them by that session's lead. Stevan,
of step 13 and of this: "do not ask me questions, I will only agree
with your recommendations anyway". So each question below is
answered by its recommendation, recorded as D120 to D130 by that
standing instruction, each his to overturn. Its adversarial review
found five ways to be WRONG: "What the review found", at the end,
and D131, which answers each. The text is kept as it was proposed.**
The shapes that
interpolate were decided at step 11a and 12b (D91 to D99) and are not
reopened: a `qq` and a heredoc use them whole. Nothing here needs a
reference, a closure or `die`; where a construct would (`"@{[ ]}"`,
`sprintf` of a reference), it stays refused with step 13's name.
Regexes are step 19: `split`, `tr`, `s///` and `=~` stay out.

**The size.** The outline says large. By `MODELS.md` it is medium in
the compiler (the lexer gains the quoting forms; the parser gains one
token and two builtins) and medium in the runtime (a formatter, a
file of its own, `runtime/format.c`); large only taken whole, with
`substr` of four arguments and the case escapes, which need lvalues
and perl's case tables. So the night builds 16a to 16c and leaves
16d, below.

Everything here about perl was run under 5.42.0 and is in
`briefs/claims16.py` (rows `T260` to `T277` and `16-...`), which
`claims.py` reads. Traps: T9, T22, T23, T79 from before, and T260 to
T277, found writing this.

**The census**: 130 probes are refused today with "later 16" as the
reason, by the first thing each meets: `qw` (48), `sprintf` (25),
`chomp` (20), a heredoc (7), `ucfirst` (5), `printf` (4), `rindex`
(3), `qq` (1); and `int` (12), `abs` (3) and `sqrt` (2), which the
census's table had put here and `SURFACE.md` puts at step 22 (the
table is mended, and those 17 move to "later 22"). Of the formats in
`t/census/run/`, `%s` and `%d` are most of them, then `%g`, `%x`,
`%03d`, `%.2f`, `%e`, `%o`; `%v`, `%n`, `%p` and `%2$s` appear once
or twice each, in probes written to find perl's corners. That order
is the build's: the quoting forms first (qw is the one most probes
meet first), then the formats, then the builtins.

#### The picture

**Every string here is a string the language has already.** `q()` is
single quotes, `qq()` double quotes, a heredoc either one spread over
lines, and `qw()` a bracketed list of single-quoted words; the lexer
turns each into the token the parser already reads, so no pass but
the lexer, and the parser's one case for `qw`, learns anything. The
risk is entirely where a string ends and what its characters mean,
and perl's rules there are text rules, not grammar.

**`sprintf` is one runtime function over a list**, as `join` is: its
format is first, its values after, and the list is built as any
list is. The format is a literal, so the compiler checks every
conversion and knows how many values it takes; the runtime does the
formatting, through C's `snprintf` for the numbers (perl's own
numbers come from the same C library, and `%.0f` of 2.5 is 2 in
both) and by hand for strings, which perl pads in characters.

**`chomp` and `chop` change a variable**: they are statements, an
assignment of the variable to itself less its newline or its last
character, so every rule about assignment already holds of them.

#### The language at step 16

16a, the quoting forms:

- **`q(...)`, `qq(...)`, `qw(...)`**, with `[...]`, `{...}` or
  `<...>` in place of the brackets, hard against the word. The string
  ends where perl's ends: brackets of its kind nest, and a backslash
  takes the character after it with it. In `q` a backslash before a
  backslash or either bracket is that character, and any other
  backslash is itself (T261). `qq` is a double-quoted string, its
  escapes and its variables exactly D43's and D91 to D99's. `qw` is
  the words between blanks (new lines among them).
- **`qw(a b c)` is `('a', 'b', 'c')`**, a bracketed list, and
  everything the language says of one holds: `qw(a b c)[1]` is a
  slice (`b`, T260), `qw(a b) x 2` a list repeated, `my ($p, $q) =
  qw(a b);` a list assignment; where one value is wanted it is refused
  unless it has one word, as `('a', 'b')` is (perl warns `Useless use
  of a constant`).
- **Heredocs**: `<<"END"`, `<<END` (the same), `<<'END'`, and each
  with `~` after the `<<`. The body is the lines after the line the
  heredoc stands on, up to a line that is `END` alone (with `~`,
  blanks and then `END`); `"END"` is a double-quoted string, `'END'`
  takes every character as it is, backslashes included (T262). With
  `~` the blanks before the last `END` are taken off every line of the
  body; a line that does not begin with them, and is not empty, is
  refused (perl dies: T263). A heredoc is a value where it stands:
  `lc <<END`, `<<END . "x"`, `print(<<END);`.

16b, formats:

- **`sprintf(FORMAT, LIST)`**, with brackets or without, as `join`
  is; **`printf(FORMAT, LIST);`** and `printf FORMAT, LIST;`, a
  statement, as `print` is, to stdout. **The format is a string
  literal with no variable in it** (any of the quoting forms that has
  none).
- **The conversions**: `%%`, `%s`, `%c`, `%d`, `%u`, `%o`, `%x`,
  `%X`, `%b`, `%B`, `%e`, `%E`, `%f`, `%g`, `%G`; the flags `-`,
  `+`, a blank, `0` and `#`; a width, and a precision after a point,
  each digits or `*` (taken from the list, before the value). What
  perl prints for each, as C's `printf` does, `%b` and `%B` too.
- **A value is taken as its conversion wants it**: `%s` as `.` makes
  a string, the width and the precision counted in characters and `0`
  padding with zeros (T268, T269); `%c` as `chr` takes a number, with
  its faults, and with no width (T277); `%d` a number cut toward zero to a whole number, as
  `substr` cuts one, and a fault outside the Ints (T265); `%u`, `%o`,
  `%x`, `%X`, `%b` and `%B` the same, a negative one as its 64 bits
  (`%x` of -1 is `ffffffffffffffff`, T266), and a Num from 2^63 up to
  2^64 as the whole number it is; `%e`, `%f` and `%g` the number as a
  double. undef is D48's fault, a string that is no number D40's.
- **The count is the format's**: one value too few or too many is a
  fault (T270), after the list is built.

16c, the rest of the builtins:

- **`ucfirst` and `lcfirst`**, named unary operators as `uc` and `lc`
  are: the first character, if it is an ASCII letter, changed; a
  first character past ASCII is a fault, as it is in `uc`.
- **`rindex(STR, SUB)` and `rindex(STR, SUB, POSITION)`**, in
  brackets, as `index`: where `SUB` last begins at or before the
  position, which is moved into the string; -1 if nowhere.
- **`chomp($x);` and `chop($x);`**, with brackets or without, of a
  scalar variable, as statements: the variable made a string as `.`
  makes one, less a newline at its end (`chomp`) or its last
  character (`chop`). An undef is D48's fault.

#### What perl does that the obvious build gets wrong

- **`qw(a b c)[1]` is `b`** (T260). A build that spliced the words
  in as a list with no brackets refuses it, or worse, reads `[1]` as
  something else.
- **`qw(a\ b)` is two words, `a\` and `b`**, and `qw(a\(b c)` is
  `a(b` and `c` (T261): the backslash goes before a bracket and
  nowhere else. So a backslash in a `qw` is refused.
- **`<<'END'` keeps every backslash** (T262): `a\\b\'c` is printed
  as it stands, where `'a\\b\'c'` is `a\b'c`.
- **A string that goes on past the end of a heredoc's line hides the
  body** (T264): `say <<END . "a⏎b";` does not compile, and `say "a⏎b"
  . <<END;` takes the body after the string's last line. A build that
  read the body from the next line in the file would be WRONG for the
  second.
- **`sprintf("%d", 1e30)` is -1, and `sprintf("%d", 9.3e18)` is
  -9146744073709551616** (T265): perl converts a double past the Ints
  as the machine does. A build that clamped, or wrapped, would agree
  with one and not the other.
- **`sprintf("%g", -$x)` is `-0` when `$x` holds `0.0` and `0` when
  it holds `0`** (T267, T79's second half): perl negates an integer
  zero to an integer. Here `-0.0` is a Num, and `%e`, `%f` and `%g` of
  a negative zero is a fault.
- **`sprintf("%05s", "ab")` is `000ab`** (T268), which C leaves
  undefined, and **`sprintf("%3s", "é")` is `  é`** (T269): the
  width is characters. So strings are padded by hand.
- **But `sprintf("%3c", 0x263A)` is `☺` with no blanks, and
  `sprintf("%3c", 0x100)` has one** (T277): perl pads a character
  past U+00FF by its bytes, and one from U+0080 by its bytes too once
  the string has a wide character in it. A width on `%c` is refused.
- **`sprintf("%s-%s", "a")` prints `a-` and warns `Missing argument
  in sprintf`; `sprintf("%s", "a", "b")` warns `Redundant argument`**
  (T270). Faults here (D15).
- **`sprintf(@a)` takes `scalar(@a)` for its format** (T22): `3` for
  `("%s-%s", 2, 3)`. A literal format refuses it.
- **`my $s = 1e15; chomp($s); say $s + 1;` prints
  `1000000000000001`** (T272): `chomp` made the number the string
  `1e+15`, and the sum is a float's. Here `chomp` makes its variable a
  string as `.` does, and a whole Num from 10^15 is D36's fault.
  (Wrong: the review's second finding, T279. `chomp` leaves a number.)
- **`chomp` of `"ab\r\n"` leaves `ab\r`** (T272's kin): only `$/`,
  which is a newline and is not in the language.
- **`printf ("%s\n", "a");` with one blank does not warn** (T273): the
  bracket closes and `;` follows, as T76 has it for `say`. The lexer's
  look along the line, which every statement word has, holds for
  `printf` too.
- **`sprintf("%vd", "1.22.333")` is `49.46.50...`**, a version string
  format (T276); `%n` writes to its argument, `%p` prints an address,
  `%2$s` picks an argument by number. Refused, each.

#### The questions, each answered by its recommendation

**Q1. Which sub-steps, and what is left (D120).** 16a the quoting
forms, 16b `sprintf` and `printf`, 16c `ucfirst`, `lcfirst`,
`rindex`, `chomp`, `chop`. Left as 16d, not proposed: the case
escapes `\U \L \u \l \Q \E \F` (perl's case tables, and they reach
across interpolation), `substr` with four arguments and on the left
of `=` (lvalues), `reverse` of a string where one value is wanted
(T23; refused today, `scalar reverse` needs `scalar` of a value),
`__FILE__` and `__LINE__` (`__FILE__` is the path perl was given,
which the oracle check and the compiled program see differently),
POD and `__END__`, `printf` to a handle (21), `fc`, `trim`, `uc` and
`lc` past ASCII. Recommended: build the most-used three whole.
Rejected: all of it in one night, partly.

**Q2. Which delimiters (D121).** perl takes any character that is not
a blank or a word character after `q`, `qq`, `qw`, and a blank or a
comment between (`q #a#` is not `q#a#`). Recommended: the four
bracket pairs, hard against the word: the census's programs have
`qw(` 124 times, and `qw` or `qq` with another delimiter four times. Rejected: perl's whole
rule (a `#` that is a delimiter in one place and a comment in another;
`q =x=`; a delimiter that is also a quote, which the oracle's reading
rule would then have to pair); brackets with a blank before them
(perl's, but one spelling is enough).

**Q3. What `qw` is (D122).** Recommended: a token of its own that the
parser reads as a bracketed list of strings, so that `qw(a b)[1]`,
`(qw(a b)) x 2` and `qw(a b) x 2` mean what they do to perl, and
`for my $x qw(a b) {...}`, `if qw(a) {...}` and `f qw(a)` are refused
as perl refuses them or guesses. Rejected: the lexer handing the
parser `(`, strings and commas (the parser would then take `for my $x
qw(a b)`, which perl does not compile since 5.18); a list without
brackets (refuses `qw(a b)[1]`, which perl runs).

**Q4. Heredocs (D123).** Recommended: `<<"END"`, `<<END`, `<<'END'`,
each with `~` or without; the terminator a word, hard after `<<`, the
`~` or the quote; one heredoc on a line, and nothing after it on that
line that goes on past the end of the line (T264). Rejected: perl's
quoted terminators with blanks (`<<"E O"`) and the empty one (`<<""`,
a body that ends at the first empty line); `<< "END"` (perl's, a
second spelling); two on a line (perl's, and rare; the second waits
behind the first, which the lexer can do when someone wants it).

**Q5. The format (D124).** Recommended: a literal, with no variable
in it, so that every conversion is checked as the program compiles
and its count is known. Rejected: a format made as the program runs
(perl takes `sprintf(@a)`'s count for one, T22; every mistake in it
would be a fault instead of a refusal, and the census has no probe
that needs it); a format with variables in it (a `%` in a variable
would be a conversion).

**Q6. Which conversions (D125).** Recommended: the fifteen above,
with the five flags, widths and precisions. Cut: `%i`, `%D`, `%U`,
`%O` and `%F` (perl's other spellings of `%d`, `%ld`, `%lu`, `%lo`
and `%f`: write those); `%a` and `%A` (hex floats, which the
language has no literal for); `%n`, `%p`, `%v`, an argument's
number (`%2$s`); the size letters `h`, `l`, `q`, `L`, `V`, `z`, `t`,
`j`, which perl ignores; a flag, width or precision on `%%`; a width on `%c` (T277); a width
or precision of 2^31 or more, which perl does not survive (T271); an
unfinished or unknown conversion, which perl prints as it is and
warns of. Rejected: perl's whole list (each of the cut has a
spelling here, or no use).

**Q7. Which numbers, and how (D127).** perl converts a value for
`%d` and the unsigned conversions as the machine converts a double,
which past 2^63 is clamped on one side and garbage on the other
(T265), and a negative zero has a past (T267). Recommended: a whole
number, cut toward zero as `substr` cuts one; for `%d` an Int, for the
unsigned ones an Int (a negative one as its 64 bits) or a Num up to
2^64; a fault outside; a negative-zero Num to `%e`, `%f` or `%g` a
fault. Rejected: perl's conversions as they are (the language's Num
past the Ints has no answer to agree with); faulting a negative
value under `%x` (perl's answer is the 64 bits, one answer, and
`%x` of -1 is the idiom).

**Q8. `printf` and `sprintf` in the grammar (D128).** Recommended:
`printf` a statement as `print` is (perl's value for it is 1, and
`say` has none here either); `sprintf` a value as `join` is, so its
list names what `join`'s names for D76, and is built and read the
same. Rejected: `printf` to a handle (21).

**Q9. `ucfirst`, `lcfirst`, `rindex` (D129).** Recommended: as `uc`,
`lc` and `index` are; past ASCII, `ucfirst` and `lcfirst` look at the
first character only, so `ucfirst("aé")` is `Aé` and only a first
character past ASCII faults. Nothing rejected.

**Q10. `chomp` and `chop` (D130).** perl gives a value (how many
characters `chomp` took, the character `chop` took), takes a list, an
array or a hash, and reads `$/`. Recommended: a statement on one
scalar variable, `chomp($x);` or `chomp $x;`, built as `$x =
chomp-of($x)`. Cut: its value (`my $n = chomp($s)`, `if (chomp
$s)`), arrays, hashes, elements, `chomp(my $x = ...)`, `chomp;` and
`chomp for ...` (`$_` is read-only), and `$/`. Rejected: values (a
`chomp` in the middle of an expression changes a variable there, and
D76's walk would have to learn it as a change); elements (the index
would be worked out twice).

#### What has nothing to choose

- `qq` and heredocs interpolate with 11a's lexer, called on the body:
  every refusal D92 to D99 has holds there unchanged.
- A string past ASCII in a `q`, a `qq`, a `qw` or a heredoc needs
  `use utf8` on a line before it, as in quotes (T73).
- `q`, `qq` and `qw` before `=>` or alone in a hash's braces are the
  words they are (T214, already built).
- `sprintf`'s list is a list as `join`'s is: D76 and D77 hold, a sub
  that returns nothing is no value in it (D79), an array flattens.
- A format's `%` is one character; `%` in a value is printed as it is
  (`sprintf("%s", "%d")` is `%d`).
- `printf`'s and `sprintf`'s numbers are C's: `%.0f` of 0.5, 1.5 and
  2.5 is `0`, `2`, `2` under perl and C alike (T275); `%f` of 1e300
  prints the double's 301 digits in both.

#### The tests

- 16a: a model, `t/models/quote.py`, of `q`, `qq`, `qw` and heredocs
  (what each body stands for), writing `same` tests; refusals from a
  table by hand, `briefs/step16a-refusals.py`.
- 16b: a model, `t/models/fmt.py`, whose formatter is Python's `%`
  operator (C's printf, written again) with the language's rules for
  values in front of it, writing `same` tests over every conversion,
  flag, width and precision, and a fault test for each fault at its
  edge (a value too few, one too many, `%d` of 2^63 as a Num and of
  -2^63 - 2048, `%x` of 2^64, `%c` of a surrogate, a negative zero to
  `%g`, undef, a string that is no number); refusals from a table.
- 16c: `ucfirst`, `lcfirst`, `rindex`, `chomp` and `chop` in a model
  too (`t/models/strfn.py`), their faults, and refusals.
- Golden numbers 2600 to 2999: 2600s for 16a, 2700s for 16b, 2800s
  for 16c.

#### How it moves the documents and the census

- `SURFACE.md`: `q`, `qq`, `qw`, heredocs In (16); `qw` with commas
  stays Cut; the builtins row splits: `ucfirst`, `lcfirst`, `rindex`,
  `sprintf`, `printf`, `chomp` and `chop` of a variable In (16),
  `substr` with four arguments and `reverse` of a string Later (16d).
- `DIFFERENCES.md`: gains rows for what a Perl programmer meets cut:
  a delimiter that is not a bracket, a format that is not a literal,
  `chomp` as a value; D120 to D130 each cited or listed as saying
  nothing.
- The census: about 100 of the 130 should get past their first
  refusal; how many come through SAME is the build's account.

#### What the review found

**Five ways to be WRONG, two ambiguities an obvious build would get
WRONG, and four risks** (`briefs/step16-review/FINDINGS.md`, by a
reader who did not write the proposal, given it and perl 5.42: a
separate Claude Code process, Opus, run from the command line, since
this session could spawn no agent of its own). Each is answered by
agreeing with perl, faulting or refusing, in that order, as D131
records; T278 to T284 have the programs, and `briefs/claims16.py` the
rows.

- **1, WRONG: in `qq` a backslash before the delimiter's bracket is
  gone before perl interpolates** (T278): `qq[$x\[0\]]` is the element
  `$x[0]` to perl, where `"$x\[0\]"` is `$x` and the text. Refused: a
  backslash before either bracket of a `qq`'s own delimiter. (In `q` it
  stays what 16a says: that bracket.)
- **2, WRONG: `chomp` of a number leaves the number** (T279): perl's
  `chomp` does nothing to a value whose string has no newline, and a
  number's never has, so `my $x = 1/3; chomp $x; say $x * 3;` is `1`.
  T272's account was wrong (its `1000000000000001` is the integer add,
  `chomp` or not). Agreed: `chomp` changes a Str and leaves any other
  value as it is (undef still D48's fault). `chop` makes the string, as
  proposed (`chop` of 1.5 is `1.`).
- **3, WRONG: a bare `%.0f` is perl's own, not C's** (T280): with no
  flag and no width, perl rounds by adding 0.5 (`F0convert`), and
  `sprintf("%.0f", 0.5000000000000001)` is `0` where C prints `1`.
  Agreed: the runtime does what perl does there, statement for
  statement, and the model too.
- **4, WRONG: `rindex` with a negative position finds nothing** (T281):
  perl adds the length of what it looks for to the position, and then
  moves it into the string; `rindex("abc", "a", -1)` is `-1`. Agreed;
  and where that sum passes 2^63 - 1 perl has two answers, by whether
  the string is UTF-8 inside: a fault.
- **5, WRONG: the string `"-0"` is a negative zero to `%e`, `%f` and
  `%g`** (T282), where D40 makes it the Int 0, and perl's answer turns
  on the string's past. A fault: a string whose number is zero and
  which has a minus sign, under those three, as for the Num.
- **6, ambiguous: what a `*` takes** (T283). A whole number, taken as
  `%d` takes one; a negative width is the `-` flag, a negative
  precision none (perl's, and C's); outside 2^31 - 1 either way a fault
  (perl prints a width of 4294967297 whole, and refuses 2^62 as it
  runs); undef D48's fault.
- **7, ambiguous: the format is checked as its value**, after D43's
  escapes (`"\x25d"` is `%d`), and a `qw` of more than one word is no
  format (it is a list).
- **8, risk: C's `printf` is glibc's here.** macOS's has no `%b`, and C
  leaves `#` on `%d` and `+` on `%x` undefined. So the integer
  conversions are formatted by hand, as perl formats them itself;
  `snprintf` is kept for `%e`, `%f` and `%g`.
- **9, risk: Python's `%` is not C's** (`%.0d` of 0, `%#o`, `%u` of -1,
  no `%b`). The model formats integers by hand too, and these rows are
  among its tests.
- **10, minor: flags perl ignores.** Refused, since none means
  anything (and `%.0c` is not ignored: it prints nothing, which the
  review's own paste missed): a flag or a precision on `%c`, and `+`, a blank or `#` on
  `%s`.
- **11, minor: a heredoc's body is the lines after its own line even
  when the statement goes on** (T284): `my @a = (<<A,⏎"x");` takes
  `"x");` into the body, under perl and here, and both then refuse what
  is left. `<<123` is refused (a word starts with a letter or `_`);
  `q(ab)x3` is refused as `"ab" x3` is (T57).

What it checked and found to hold: the integer conversions against
glibc over 29,190 cases and the float ones over 16 values with every
flag, all agreeing but `%.0f`; `%s` padded in characters, so T277 is
`%c`'s alone; D127's ranges; the `q` backslash rules; `qw`; `<<~`;
`ucfirst`; `index`; `chop`; repeated flags.

#### 16, as built

**Built** (2026-11-27, by Fable 5.2, in a worktree beside steps 13 to
15): 16a, 16b and 16c, each green and committed; 16d is left (D120).

**16a, the quoting forms.** The lexer alone, in functions of its own
that call 11a's `escape` and `variable` and change neither: `closing`
finds where perl's string ends, `body` reads what is between (for a
`qq` and a double-quoted heredoc as double quotes, refusing whatever
runs past the end perl found), `quoteLike` is `q`, `qq` and `qw`,
`hereDoc` reads a heredoc's body where it is met and leaves a note
that the main loop takes up at the end of the line: it jumps the
body, and refuses anything that crossed the line first (T264). `qw`
is a token of its own, and the parser's `primary` reads it as a
bracketed list, sliced as one. `sub q(...)` is still the refusal it
was (a sub named for a word of perl's), which the first full run
caught. **The oracle check's reading rule learned the four forms**
(a heredoc's apostrophe had been listed as open in `TRAPS.md`, "The
checks themselves"): three fixtures, each failing the old rule.

**16b, formats.** `compiler/src/format.ts` reads the literal's value
and refuses what D125 cuts; `sprintf` is a `listop` beside `join`,
`printf` a statement beside `print`, and the format is the list's
first value. `runtime/format.c` works through the format twice, as
`join` does its list: once to count, where every fault is met, and
once to write, after the one allocation. Integers by hand; floats
through `snprintf`, but for the bare `%.0f`, which is perl's
`F0convert` ported (T280). The 2^31 limit is tested from C
(`runtime/tests/format.c`).

**16c.** `ucfirst`, `lcfirst` and `rindex` are rows of `names.ts` and
functions of `runtime/strfn.c`. `chomp` and `chop` are a new kind of
name, `changer`: the parser builds `{ $x = chomp-of($x); }`, an
assignment in a block of its own, so that every rule about assignment
holds (a loop's variable is refused by D17's own check) and it is the
value of nothing: a sub that ends in `chomp $x` has no value, where
perl's has the count.

**Tests**: 2600 to 2603 from `t/models/quote.py`, 2620 to 2656
refusals (`briefs/step16a-refusals.py`); 2700 to 2703 from
`t/models/fmt.py` (about 860 lines), 2720 to 2746 faults and 2760 to
2790 refusals (`briefs/step16b-tests.py`); 2800 and 2801 from
`t/models/strfn.py`, 2820 to 2828 faults and 2840 to 2854 refusals
(`briefs/step16c-tests.py`); 1,382 golden tests and 147 unit tests on
this branch, 935 statements about perl (77 of them this step's).

**Broken on purpose** (`briefs/step16-mutations.py`): 77 of 83 caught
the first time. Three were holes, closed: nothing told a `qw` of one
word from a string under `x` (`qw(a) x 3` is three values), no
`rindex` had a piece that was there and a position below zero, and
nothing showed that a sub ending in `chomp` has no value (2828). Three
change nothing a program can see: `%s` of undef faults in the string
it makes anyway, `rindex` can't match in the middle of a character
since a piece never begins with a later byte, and a literal format
reads the same in either context.

**The census** (`make census`, then `--sort`): of the 130 probes that
waited for step 16, **64 are SAME now**, 7 LOUD (each a fault perl
warns at: a missing argument, a negative zero, a string that is no
number), 30 refused by design and moved to `by-design/` (22 by D130,
`chomp` as a value or of an array; 3 by D125, 2 by D121, the rest
behind older decisions), 20 wait for step 22 (`int`, `abs`, `sqrt`,
which the census's table had wrongly put here, and the left shift),
1 for step 19, and 8 are open. **1,083 SAME, 131 LOUD, 2,019 REFUSED
(1,124 for a later step, 895 open), 1 UNJUDGED, of 3,234 run; 2,346
by design; no WRONG**, and no probe left SAME. The table gained rows
for D121, D125 and D130.

**The documents**: `LANGUAGE.md` four sections; `SURFACE.md` the
quoting rows and the builtins row split; `DIFFERENCES.md` nine rows
and 16d under "Decided, not built"; `DESIGN.md` the negative zero;
`briefs/step16-status.md` what CLAUDE.md's Status should gain, since
this branch does not edit it.

**What is left, 16d**: the case escapes `\U \L \u \l \Q \E \F`;
`substr` of four arguments and on the left of `=`; `reverse` of a
string where one value is wanted (T23); `__FILE__` and `__LINE__`;
POD and `__END__`; `printf` to a handle (21); `uc` and `lc` past
ASCII; `chomp`'s value, if the census's 22 probes are thought worth
D76 learning it. **Not done on this branch**: Stevan's Mac (the
integer formats are by hand for it, but `%e %f %g` are its libc's);
and the review was one reader, a separate process, not the usual
sub-agent.

#### 16 merged with 13a and 15

Merged 2026-11-27 after 13a and 15. The code merged without a conflict
of meaning: names.ts has both kinds, the parser's refusals of `try`,
`...` and `chomp` as values stand together, codegen has `die`, `warn`
and `sprintf` at the head of `listop`, rt.c includes all four files.
**A reference in what 16 added** is D112's fault, through `to_str` and
the numbers 13a already guards: `sprintf` and `printf` under every
conversion, `ucfirst`, `lcfirst`, `rindex` (either string or the
position), `chop`, and a reference interpolated by `qq` or a heredoc;
`chomp` of a reference leaves it, as perl does (it had faulted `not a
value`). A chain in `qq` or a heredoc is refused for step 13d, as in
double quotes, by the same function; `sprintf`'s and `printf`'s lists
are walked for D109 as `join`'s. Tests 3820 to 3837.

#### What the census's reading asked for

**Proposed 2026-11-27, by Fable 5.2, in a worktree of its own
(`step-16d`, from the branch `census-read`) while step 17a is built in
the main tree; each question answered by its recommendation under
Stevan's standing instruction of 2026-11-27 ("I pre-approve all your
recommendations"), recorded as D250 to D253, each his to overturn.**
Its input is `docs/briefs/census-open/README.md`, list (c): the cheap
refusals, ranked by the probes they free. Its fifth item, `do { }` as a
value, is machinery and is not taken; nor `exists` and `delete` of an
array's element (its (d), Stevan's), nor a bare `shift`. Everything
said here of perl was run under 5.42.0 and is a row of
`briefs/claims16d.py`. Traps T660 to T663, found writing it. The size:
small, four parser changes and one runtime function; my model agrees.

**1. `scalar` without brackets (D250).** `scalar @a`, `scalar %h`,
`scalar keys %h`, `scalar values %h`, `scalar $r->@*`, `scalar @{ $r
}`, `scalar %{ $r }`: the same node as with brackets. perl's `scalar`
is a named unary operator over any expression, and reads on through
whatever binds tighter than one: `scalar @a + 1` is `scalar(@a + 1)`,
4, and `scalar @a[1]` a slice (a warning). Every such reading gives
what the other grouping gives (the operand of `+ - . x **` is a count
either way: `16d-scalar-reads-on`), but the language does not lean on
that: **an operator that binds tighter than a named unary after the
array or hash is refused**, `write scalar(...)`, as `keys %h` without
brackets already is (T220). `scalar $x` stays refused, brackets or not
(perl's takes any expression). `scalar reverse` is 16d's.

**2. `$#a = N;` (D251).** A statement that makes the array N + 1 long,
cutting it or growing it with undefs, as perl does (`16d-lastindex`;
an element grown so is undef, and not `exists`, which the language
does not have of an array's element). Also `$#{ EXPR } = N;` and `EXPR->$#*
= N;` (13b refused the second: "as `$#a = N`"), which make the array
through an undef as `push` does (D107, T344: perl makes it). N is a
whole number by the rule of an index (cut toward zero: perl's `$#a =
1.7` leaves two elements, `-0.5` one, `16d-lastindex-cut`); **below
-1 a fault**, `an array's last index set below -1` (T660: perl empties
the array in silence for -2 or -5, a spelling no program means);
undef and a string that is no number are D48's and D40's faults
(perl warns). The right side first, then the array (perl's order for
an assignment). **A statement alone, with `=`**: perl's has a value
(`($#a = 0)` is 0) and takes `+=` and `++` (`16d-lastindex-value`),
all refused; in a block of its own, so that a sub that ends in one has
no value (perl's would be N), as `chomp` is (D130). To every walk it
is a builtin that changes the array, as `splice` is: D76's order, D77,
the freeze (`16d-lastindex-foreach`: perl cuts the array under its
own `foreach` and stops the loop; here the freeze's fault), and D109
(through a reference it changes what references reach, and may make
its head). The runtime gains `rt_last_index_store`, in a file of the
step's own, `runtime/more16d.c`. `SURFACE.md`'s two rows (Cut beside
`$r->$#*`, Later two rows on) become one, In.

**3. `undef EXPR;` (D252).** `undef $x;`, `undef $a[I];`, `undef
$h{K};`, `undef @a;`, `undef %h;`, and through a reference, `undef
$r->[0];`, `undef $r->{k};`, `undef $r->@*;`, `undef @{ $r };`, `undef
%{ $r };`, `undef $r->$*;`, `undef ${ $r };`, with brackets or
without, a modifier after it or not: **read as the assignment it is**,
`$x = undef;`, or `@a = ();` and `%h = ();` for a whole container, so
that every rule an assignment has holds with nothing new (a loop's
variable is read-only, D17: perl's `undef $x` in a `foreach` changes
the list's element, `16d-undef-foreach`; the freeze; D76; D109, a
store through a reference making its hops, as perl's `undef
$u->[1]` and `undef @{ $u }` make `$u`, `16d-undef-ref`). perl's
`undef $a[3]` makes the array four long, as the assignment does.
**A statement alone**, in a block of its own, as `chomp` is: perl's
gives undef (`my $y = undef $x`), and `undef $x, print ...` is a
list. **Refused**: a slice (T661: perl's `undef @a[0, 1]` makes only
the last element undef), anything else after `undef` that is no
target, and `undef` with a target where a value is wanted (as now:
`undef before '$x'`). The lexer read `%` after `undef` as the modulus;
it is a hash there now, as perl has it.

**4. `do { ... } while TEST;` and `until` (D253, amending D58).** The
block runs, then the test, again while it holds. **It is no loop to
perl** (T64, `T64-last`): a `last` or `next` with no label in its
block leaves the loop round it, in silence, or dies with none; **so it
is refused, as D59 refuses one in a bare block**; with a label it
leaves the labelled loop round it, as perl does (`16d-do-while-label`).
**It takes no label** (T662: perl's `L: do { last L } while ...`
compiles and dies `Label not found` when it runs): refused by D61 as a
label on what is no loop. A `my` in the block is new each time round
and not seen by the test (perl does not compile `do { my $j } while
($j)`, `16d-do-while-my`: the resolver refuses it as undeclared). A
`my` in the test is refused (perl declares it for after the
statement). **A `die` in the test is refused** (T663: perl 5.42 runs
`do { ... } while (die "x\n")` for ever, the block never once; a test
that asks it cannot end), and a `warn` not ending in a newline is
refused there as in a `while`'s test (D150, T316: perl names its own
line). **Refused**: `do { }` followed by anything but `while` or `until`
(`do { } for`, `do { } if`, `do { };` and `do { }` as a value), and a
second modifier (perl does not compile it). A fault in the test names
the line of the `do`. In the tree a `while` with `post` and one block
for its body; in the C a `for (;;)` with the block and then the test.
D58 rejected exactly this ("a loop form of its own, with `last` and
`next` refused inside its block") for want of `do BLOCK`; the census
asks for it (11 probes, 8 freed), and the form never has a value, so
D18 has nothing to say of it.

**Tests** (6000 to 6099): `same` tests by hand with perl's answers for
each of the four (golden `.expected` from `make oracle`); a fault test
at each new fault's edge (-1 and -2 for `$#a`, undef, a string, the
freeze, through undef by a builtin that reads); refusals from a table
by hand, `briefs/step16d-refusals.py`. 768 and 2146, refusals today,
become `same` tests. **The census**: the 10, 8, 11 and 8 probes of
the four causes are expected to free 10, 8, 8 and 5 (the reading's
estimates). **DIFFERENCES.md**: the rows for `$#a = N`, `undef $x`
and `do { } while` lose what is now in, and gain what is refused of
them (a value, `+=`, a label, a slice).

**Three more, asked for by the examples track** (the coordinator,
2026-11-27, from `examples/BENDS.md` on the branch `examples`: 54
programs written as a Perl programmer writes them; its claims are
`claims24.py` there, and those this part leans on are rerun as rows of
`claims16d.py`).

**5. `EXPR or die LIST;`, `EXPR or return ...;`, `or last`, `or next`,
and `and` likewise (D260, amending D56 and D146).** perl's meaning is
plain (`16d-or-die`, `16d-or-return`, `16d-or-next`): the expression,
then the statement after the word if the expression's value is false
(`or`) or true (`and`); it is `STATEMENT unless EXPR;`, written the other
way round, and the language reads it so (an `if` modifier, `joined`).
D56's reasons, each answered: **two statements joined** (`$x = 1 and $y
= 2;`) stay refused, for what may follow the word is exactly `die
LIST`, `return`, `return EXPR`, `last` and `next` with or without a
label, and nothing after them; **`Found = in conditional`** (perl warns
where the right of `=` is a constant, `16d-or-die-constant`) is D53's
refusal already, the left being tested; **the `my`**: `my $f = E or die
...` declares `$f` for what follows the statement, as perl has it, and
the statement after the word does not see it (perl does not compile
`my $f = $y or die "f is $f"`, `16d-or-die-own-variable`: the resolver
reads the left after the right, as for any modifier, and refuses it as
undeclared). **Refused**: an assignment of a list on the left (T670:
perl tests the count of the right side, `my ($p) = (0) or die` does
not die; D78 refuses it as a value already), a modifier after (perl's
is over the whole statement), anything but those four after the word.
D150 holds: a `die` with no newline in a statement over two lines is
refused, as anywhere.

**6. `sort(LIST)` and `sort({ ... } LIST)`, the bracket hard against
the word (D262, amending D89).** perl is silent for it and reads in the
brackets what it reads after a bare `sort` (`16d-sort-brackets`), so
every refusal of a bare `sort` holds inside them: a word first is a sub
to compare by (T671: `sort(l("cab"))` calls `l`, and `sort(l ("cab"))`
sorts by it, with a warning; refused, as T189 has it), a scalar first
likewise (`sort($by @x)`). **Refused**: a blank before the bracket (perl
warns, T190), a subscript after the brackets (perl does not compile
it). `map(...)` and `grep(...)` stay refused (D85: their block form is
the one in; `map(EXPR, LIST)` is the other).

**7. A `die` or `warn` over several lines whose message ends in a
newline through a concatenation or a `sprintf` (D261, amending D150).**
"Written to end in a newline" grows two cases, each one perl adds no
line to (`16d-die-concat`, `16d-die-sprintf`): the last argument a
concatenation whose last piece is written to end in one (a literal, an
interpolated string's last text, or a concatenation again), or a
`sprintf` whose format, a literal (D124), has a newline for its last
character (no conversion can follow it). **Not taken**: a `join`, whose
last item decides (`16d-die-join-last`: perl adds no line when it ends
in one, but the compiler cannot see it); a format whose newline is not
last (`16d-die-sprintf-inner-newline`); `x`, which may repeat it no
times.

**Tests** for 5 to 7: 6004 to 6006 `same`, 6033 and 6034 faults, 6082
to 6098 refusals, from the same table.

##### The freeze's exception for a lone range (D259: overturns a note of D81, and Stevan's to veto)

**This overturns D81's "the freeze is by name, and not by reach:
`for my $i (0 .. $#a)` freezes `@a`" and its "an exception for a
range's ends, which is sound and can be added", and widens D166.
Stevan's to veto; built on the standing instruction because the review
could not break it.** The census found 85 of its 178 LOUD probes are
the freeze, most of them the commonest loop in Perl, `for my $i (0 ..
$#a) { $a[$i] = ... }`, and the examples track met it in an insertion
sort.

**What perl does** (T668, run): a loop over one range works its two
ends out once, before the first time round. Nothing the block does to
what they name changes the loop: elements stored, `push`, `shift`, `@a =
()`, `$#a = 0`, `$h{$k} = 1` under `1 .. keys %h`, `push $r->@*` under
`0 .. $#{$r}`, a store to `$a[1]` under `$a[0] .. $a[1]`, and a sub
called in an end runs once (`16d-range-sub`). The loop's variable is a
new number each time round, never a scalar of the list's (T669: a sub
with no name over it, with a scalar end changed after, sees 1, 2, 3).

**The rule**: a `foreach` (and `for (...)`, and the `for` modifier)
whose list is **one range and nothing else** (the shape step 9b counts
in C and builds nothing for; behind a unary plus too) **freezes nothing
its ends name**, arrays, hashes and what references reach alike; **D77
has nothing to guard there** (T172: a scalar end changed in the block,
perl's ends being fixed); **and D166's refusal of a sub with no name
over the loop's variable does not apply**. Everything else stays: a
range among other items, under `reverse`, `map`, `grep` or `sort`, and
the lists of `map`, `grep` and `sort` themselves (built, and frozen, as
now), and a loop over an array itself (T13: perl walks the array). The
loop's variable stays read-only (perl lets the block change its own
copy: `16d-range-variable`; D17's rule is one for every loop).

**Why it cannot be wrong**: the generated code works the ends out into
two C integers before the loop and counts between them (9b); nothing
reads the ends again, so no store the block makes can be seen by the
loop, which is exactly perl's behaviour. The freeze's only job was to
stop a change the loop would see, and here there is none.

**Tests** (6200 to 6299): 6200 to 6202 `same`, 6220 to 6224 faults
(what stays frozen), 6250 to 6252 refusals.

#### 16d

**Proposed 2026-11-27, by Fable 5.2, in the worktree `step-16d`, after
the census's part above; each question answered by its recommendation
under Stevan's standing instruction, recorded as D254 to D258, his to
overturn.** D120 left these; `printf` to a handle is step 21's and
stays out. Everything said of perl is a row of `briefs/claims16d.py`;
traps T664 to T667 and T672, found writing it. The size: medium, as the
outline said of 16d (the case tables are a generated file; the rest is
the lexer and small runtime functions); my model agrees.

**`substr` of four arguments (D254).** `substr($s, OFFSET, LENGTH,
REPLACEMENT);` puts the replacement where three arguments' piece is:
perl's rule for the piece is three arguments' exactly (held over every
offset and length from -7 to 7 on a string of four: `16d-substr4`), and
where three give undef with a warning four die (`16d-substr4-outside`):
here both are the fault `substr outside of string`. **A statement of
its own, on a scalar variable**, read as `$s = <the new string>`, in a
block of its own, so every rule of an assignment holds (a loop's
variable is read-only: perl changes the list's element,
`16d-substr4-loop`) and it is no sub's value. perl gives the piece taken
out as its value (`my $old = substr($s, 0, 1, "X")`): refused, with an
element, a chain or anything but a scalar variable as the first
argument (the index would be worked out twice). An undef `$s` or
replacement is D48's fault (perl warns). **`substr(...) = ...` and
`\substr(...)`, perl's lvalue `substr`** (`16d-substr-lvalue`): cut, as
SURFACE.md had it, D17's places that do not flow: the four-argument
form says it.

**POD, `__END__` and `__DATA__`; `__FILE__` and `__LINE__` (D255).**
A line that begins `=` and a letter, where a statement may begin, starts
POD, to a line that begins `=cut` and no more of a word, or the end of
the file: a comment. **`=cut` alone begins POD too** (T666: perl ends
it only at a later `=cut`), `=cutting` does not end it, `=cut back`
does (`16d-pod`). Anywhere else such a line is refused (perl: a syntax
error, `16d-pod-mid-statement`; a line that begins with a blank is no
POD, and is read as code). **A `# line N` comment inside POD moves
perl's lines all the same** (T667), so it is refused there as D147
refuses it outside. **`__END__` and `__DATA__`** where a statement may
begin end the program; nothing after is read (`16d-end`); in the
middle of a statement refused (perl: a syntax error). `<DATA>` stays
out (D20). **`__LINE__` is the line of the token itself** (T665:
`say "a",\n __LINE__` is the second line, unlike a `die`'s), an Int;
**`__FILE__` the path perl is given**, which is the path the program
was compiled from (D10), a string; refused when the path is not
printable ASCII (perl's is bytes). `__LINE__()` is refused (no
brackets, as `true`'s), `__LINE__ => 1` is the string, as perl has it.

**The case escapes, `\U \L \Q \E \u \l` (D256).** perl's rules nest and
replace one another (`16d-case-replaced`: `"\Uab\Lcd\Eef"` is
`ABcdef`, the `\L` ending the `\U`); the language takes a plain subset,
in double quotes, `qq` and a heredoc that interpolates. **`\U`, `\L`
and `\Q` each begin a run** to `\E` or the end of the string, its text
and variables made `uc`, `lc` or `quotemeta`; **another of them inside
a run is refused**. **`\u` and `\l` cover all that follows them to the
end of the string** (perl's do: `"\u${x}d"` with `$x` empty is `D`,
`16d-case-escapes`), each `ucfirst` or `lcfirst` of the rest, nesting
(`"\u\lABC"` is `ABC`); first in a run they apply over it (`\L\u` is
`\u\L` to perl), and anywhere else in a run they are refused. **`\E`
with nothing to end is refused** (perl warns, `16d-case-useless-E`),
**`\F` is refused** (fold case: `lc` for most strings, but perl folds
`ß` to `ss`). An undef or a reference in a run is D48's or D112's
fault, through the builtin. `quotemeta` itself is in, as the named
unary operator it is: what `\Q` is.

**`uc`, `lc`, `ucfirst`, `lcfirst` and `quotemeta` past ASCII, by perl's
own tables (D257).** perl's are full case mappings (`uc("ß")` is `SS`,
`lc("İ")` two characters, `ucfirst` a titlecase, `ǆ` to `ǅ`; no final
sigma, `16d-no-final-sigma`; no locale). **The table is perl's answer,
not Unicode's from memory**: `briefs/step16d-cases.py` asks perl 5.42
what each function makes of every character from U+0080 to U+10FFFF
but the surrogates, and writes `runtime/cases16d.c` (1,526 `uc`
mappings, 1,434 `lc`, 1,453 `ucfirst`, 1,434 `lcfirst`, and the 6,953
characters `quotemeta` quotes, in 35 ranges); `--check` says whether the
file is what perl gives. It asks perl too that a string is mapped a
character at a time, over 20,000 random strings, and that is true **but
for one thing (T664): perl's `uc` of two U+0345 together makes one
U+0399**. That is a fault, `uc of two U+0345 together`; one U+0345 alone,
or apart, maps as the table says. A character past ASCII printed still
needs `use open` (D39).

**`scalar reverse LIST` (D258).** The list joined with nothing, its
characters in the other order (`16d-scalar-reverse`), in brackets or
not. `reverse` where one value is wanted by context alone (`my $x =
reverse "ab"`, T23) stays refused: perl decides by context, and with
`scalar` the program says which it means. **A list with nothing in it
is a fault** (T672: perl's `scalar reverse(@e)` of an empty array
reverses `$_`, `cba` in a loop over `"abc"`): `scalar reverse of an
empty list`. `scalar reverse` with no list is refused (perl's `$_`).

**Tests** (6100 to 6199): 6100 to 6106 `same` from perl, 6130 to 6143
faults and 6160 to 6188 refusals by hand, from `briefs/step16d-tests.py`;
209 and 2636, refusals of `\U` before, are `same` tests now; 110, 158
and 159 move with the `str` model, which knows two characters past
ASCII now and asks nothing else (158 and 159 fault where the character
is printed, without `use open`).


#### What the census's reading asked for, 16d and the lone range, as built

**Built** (2026-11-27, by Fable 5.2, in the worktree `step-16d`): the
seven items of the census's part, 16d whole, and the lone range's
exception, each to its proposal above; two commits for the lot, the
proposal and then the build, since the parts share every file of the
compiler (the order asked for was kept in the work, not in the
history).

**The review was the builder's own**: no second agent could be spawned
in this session (no tool for it), so each part's review was a separate
pass with generators held to perl, kept in `briefs/step16d-review/`:
`part1.py` (random programs over the census's seven items and what they
meet: 450 programs in two runs, then 150 more with items 5 to 7; no
WRONG), `part2.py` (every character from U+0080 to U+10FFFF through
`uc`, `lc`, `ucfirst`, `lcfirst` and `quotemeta`, 9,883 lines of
mappings, the same as perl's; 200 random strings of case escapes and
variables; 60 programs of `substr` of four and `scalar reverse`),
`part3.py` (200 random loops over one range whose ends name arrays,
hashes, scalars, references and subs, the block changing all of them,
a quarter with a second item: 182 SAME, 11 LOUD, 7 refused, no WRONG).
**What the review found, writing and running it**: T672 (`scalar
reverse` of an empty list reverses `$_`: a fault now), T663 (perl runs
`do { } while (die ...)` for ever), T664 (perl's `uc` of two U+0345), and
that `substr` of four with a start before the string but an end inside
it inserts at the start, as perl does (a test of the builder's had it
wrong: 6131 is the edge now).

**In the compiler.** The parser: `scalar` bare (`arrayOp`, `shut`), `$#a
= N` an `arrayop` `$#=` (a name of `names.ts`, shape `resize`) in a
block, at a statement's head alone (`statementAt`); `undef EXPR;` an
assignment in a block; `do { } while` a `while` with `post` and one
block; `EXPR or die` an `if` with `modifier` and `joined`, whose test
may hold a `my`; `sort(` hard against the word read as the bare form
(`sortBody`); D150's newline through a concatenation or a `sprintf`
(`newlineAtEnd`); `substr` of four (`changes` on its name) an assignment
in a block; `scalar reverse` a `listop` `scalar reverse`; `__LINE__` an
Int, `__FILE__` a Str (`parse` takes the path). The lexer: `%` after
`undef` is a hash; POD and `__END__` (`statementMayBegin`); the case
escapes (`casing`, a stack of runs; a `case` piece the parser makes an
`apply`). The resolver: `do { } while`'s block a bare one marked `post`;
a lone range binds no frozen arrays (`loneRange`, in `shapes.ts`). The
checker: D77 and D166 skip a lone range; `$#=`'s argument one value and
a maker of what it goes through.

**In the runtime**, `runtime/more16d.c`, which rt.c includes:
`rt_last_index_store`, `rt_substr4`, `rt_reverse_string` and
`rt_reverse_some`, `rt_quotemeta`, and `case_string`, which `rt_uc`,
`rt_lc`, `rt_ucfirst` and `rt_lcfirst` now call (the old ASCII-only
functions are gone); `runtime/cases16d.c`, generated.

**Tests** (`briefs/step16d-tests.py` writes them all, `same` programs
without their `.expected`, which is perl's): 6000 to 6006 `same`, 6020
to 6034 faults, 6050 to 6097 refusals (the census's part, 6097 a hole
the breakages showed); 6100 to 6106, 6130 to 6143, 6160 to 6178 (16d);
6200 to 6202, 6220 to 6224, 6250 to 6252 (the lone range); 768, 1255,
2146, 209, 2636, 2820, 2821, 3109, 3110, 3537, 762, 868 and 972 moved
kind, refusals or faults before and perl's answers now; 110, 158 and
159 move with the `str` model (rerun, not patched: it knows the two
characters past ASCII its tests change, and leaves the rest out as it
leaves a fault out); two fixtures of the oracle's reading rule, which
takes `undef %h` as owning the hash (`same-hash-undef`, and
`same-hash-undef-shown`, which fails without the rule's change and with
it). 2,293 golden tests.

**Broken on purpose**: `briefs/step16d-mutations.py`, 64 breakages of the runtime and every pass of the compiler, against every test of the branch and those it moved. **The first run caught 60**: four were holes, each closed with a test (a concatenation over two lines whose last piece is no newline, 6097; `$#{ $r } = N` making a scalar its loop names, which D109 refuses, 6098; `__LINE__` in an expression statement over two lines, in 6103; a lone range under a unary plus, in 6200). Two more were caught the first time only by 6103 and 6200, whose programs changed while the run went on, and are counted among the four. **The second run caught all 64.** The runtime gained no unit test: the golden tests are its net, and every breakage of it was caught by one.

**The census** (`make census`, then the reason table's rows for the new
messages and `--sort`; against `census-read`'s 1,363 SAME, 181 LOUD, 720
REFUSED of which 655 later and 65 open, 4 UNJUDGED, of 2,268 run, 3,616
by design): **1,415 SAME, 170 LOUD, 668 REFUSED (639 later, 29 open), 4
UNJUDGED, of 2,257 run; 3,627 by design; no WRONG**, no probe left
SAME. 52 probes became SAME: 13 `scalar` without brackets, 12 the
freeze, 8 `$#a = N`, 8 `do { } while`, 5 `undef`, 3 POD, 2 `substr` of
four, 1 `scalar reverse`; one became LOUD (`scalar reverse` of an empty
list); 11 moved to `by-design/` (behind D17, D254, D43, D20). **Of the
85 LOUD probes that were the freeze, 12 are SAME and 73 stay LOUD**:
those walk the array itself (`for my $x (@a) { $a[0] = 7 }`, perl5-son's
aliasing probes), which the reading had counted with the range's; none
became WRONG. The table: rows for D250 to D256, D260 and D262; the rows
of `scalar needs brackets`, `$#a = N` and 16d's old messages out;
`\N{...}` is D43's (it was put at 16d).

**The builder's defaults** (each in its decision): `$#a = N` with `=`
alone and below -1 a fault; `undef` of a slice refused; a `my` or a
`die` in a `do { } while`'s test refused; `substr` of four on a scalar
variable alone; the case escapes' subset; `uc` of two U+0345 a fault;
`scalar reverse` with `scalar` written; the lone range's exception for
`foreach` alone, not `map`, `grep` or `sort`; `or die` with four
statements after the word and nothing after them; `sort(` with every
bare refusal inside; D150's newline through two shapes and no more.

**Doubtful or left**: D259 overturns D81's note and is Stevan's to
veto; `do { }` as a value, `exists`/`delete` of an array's element and a
bare `shift` stay out, as asked; `\F` is cut where perl's fold could be
tabled as the case functions are; `quotemeta` is in as a word, which no
one asked for, because `\Q` is it; a path with a character past ASCII
makes `__FILE__` a refusal; the review was not a second agent's.

#### What the independent review found

**Reviewed 2026-11-28 by a second reader** (Fable 5.2, a session that did
not write the step), given the proposals above, D250 to D262, the tree
at c9c2fd8 and perl 5.42, and asked for a program the compiler takes,
that runs without a fault, and prints what perl does not. Its account,
with each finding's program and both outputs, is
`briefs/step16d-review/README.md`, "The independent review"; its driver
and its cases, 9,872 programs by hand and from generators, on the tree with the fixes 4,933 SAME, 930 LOUD, 3,710 refused, 293 perl does not compile, no WRONG, are
`briefs/step16d-review/reader/`.

**Five ways to be WRONG, T673 to T677, each fixed; no decision took a
new number, and four have an amendment note (D251, D255, D256, D257),
each the reviewer's default and Stevan's to overturn.**

- **T675: `uc` of a U+0345 before a combining mark** printed the capital
  iota before the mark, where perl moves it past every mark that follows
  (`uc "\x{345}\x{300}"` is U+0300 U+0399) and makes one iota of two
  with only marks between. D257 knew the one case of two together
  (T664); its generator's check of "a character at a time" had no mark
  after a U+0345 in its pool. A fault now, D257's choice widened; the
  marks (2,501, perl's `\p{M}`) are asked of perl by
  `briefs/step16d-cases.py` and kept in `runtime/cases16d.c`.
- **T677: a `\u` or `\l` first in a run** was put outside the run, over
  the rest of the string, for every run. perl swaps `\L\u` and `\U\l`
  alone; any other is in the run and ends at its `\E`
  (`"\U\u$e\Eabc"` with `$e` empty is `abc`, and the compiler printed
  `Abc`). As perl has it now; `\E` hard after such a `\u` or `\l` is
  refused (perl's `"\U\u\Eabc"` is `ABC`, by no rule).
- **T676: `$#a = N or die`** was taken, D260 not knowing D251's
  "a statement alone": perl warns `Found = in conditional` where N is a
  constant, and for `$#a = -1 and die` perl dies and the compiler went
  on. Refused.
- **T674: POD after the block of a `do`, `map`, `grep` or `sort`, and
  after a `;` in a `for`'s brackets**, was taken for POD; perl does not
  compile it there. Refused, and `__END__` with it.
- **T673: `=_x`** began POD; to perl POD begins with `=` and a letter.

**What stood**: D259 over 1,347 programs written to break it (the ends
worked out once in every shape, the outer loops' freezes given back on
every way out, closures, `map` and `sort` still freezing); D260 but for
T676 over 2,249; D261 over 952 (the judge of "ends in a newline" never
says so wrongly); D250, D258 and D262 over 2,043; `substr` of four,
`__LINE__`, `__FILE__` and `quotemeta`.

**Tests**: 6260 to 6273, from `briefs/step16d-review/reader/tests.py` (a
table by hand; the three `same` tests' answers are perl's, from `make
oracle`); each but the two that show what stays in was red on the tree
before its fix. Twelve rows of `briefs/claims16d.py`. **The census**
(`make census`, rerun after the refusals): unchanged, **1,415 SAME, 170 LOUD, 668 REFUSED, 4 UNJUDGED, of 2,257 run, no WRONG**, no probe left SAME and none moved: no probe had met any
of the five. **Broken on purpose**: nine breakages of the fixes added to
`briefs/step16d-mutations.py` (72 now, each piece of text still there),
the nine run and each caught by a test of 6260 to 6273; `quoted` in
`runtime/more16d.c` goes through the new `in_ranges`, and the breakage
that names it was reworded.

**Notes, nothing WRONG**: `LANGUAGE.md` said "Not yet" of the case
escapes in one place and listed them as refused in another (mended); a
fault in the test of a `do { } while` names the `do`'s line where perl
names the block's last statement's (both fault); a `\u` after a run's
start stays refused though perl's rule for it is now known.

**What the reviewer doubts**: the fault for U+0345 before a mark, where
perl's rule could be ported now that the table of marks is there; that
the case escapes' rules were read from perl's answers and not its
source, held over 1,400 random strings of the subset; nothing was run
on a second machine.

### 17. Classes (17a and 17b done), the built part

*Moved from `PLAN.md`; the rest of step 17 (the proposal, and 17c) is still there.*

#### 17a, as built

**Built** (2026-11-27, by Fable 5.2, alone, on D170 to D178 and D187).
**The Size line**, large, and "17a alone is about 13a's", match the
workbench's `docs/MODELS.md` for this model: every pass of the compiler, a
file of the runtime, and one session.

- **What is in**: `class NAME { ... }` and `class NAME :isa(PARENT) { ...
  }` at the top level, under `use experimental 'class';` (a pragma of
  D16's list now, the one spelling); `field $x`, `field @a`, `field %h`,
  defaults with `=`, and with `//=` and `||=` for a `:param`; `:param`,
  `:param(NAME)`, `:reader`, `:reader(NAME)`, `:writer`, `:writer(NAME)`;
  `method NAME SIGNATURE BLOCK` and `method NAME BLOCK`; `my method` and
  `$self->&NAME(...)`; `ADJUST BLOCK`; `NAME->new(PAIRS)`,
  `__CLASS__->new(PAIRS)`, `__CLASS__`; `EXPR->NAME(ARGS)`, `EXPR->NAME`,
  `$self->SUPER::NAME(...)`; `EXPR isa NAME`; `blessed` and `reftype`,
  named unary operators as `ref` is; `main::NAME(ARGS)` and
  `\&main::NAME`. Every refusal of D171, D173, D174, D177, D178 and D187,
  each with a test. **Construction is perl's two passes** (T400): the
  constructor looks at the pairs first and faults for an odd count, an
  unknown name, a name twice (D187) and a missing required one, before
  anything is made (D178, T435); then the instance, in a slot; then each
  class's fields, root first, each argument copied at its field's turn
  from where the caller has it (T427); then every `ADJUST`, root first.
  **A method call** works out its invocant, then its arguments, and reads
  the invocant where it is when the call is made (T405, T429); the
  runtime finds the method by its number in the object's class's table,
  and the generated code calls it (D83). **Every walk** (D18's shapes,
  D57, D69, D76, D77, D109, T230's rule) takes a method call as a call of
  every method of its name (D172), a `my method` and `SUPER::` as a call
  of the one function they name, and `new` as a call of every field
  default and `ADJUST` of the chain (and of every class below, for
  `__CLASS__->new`), its defaults being the functions of the fields
  (D178); a reader reads its field and a writer stores, being methods of
  one statement each. **A field is a container** (D175): a loop over one
  freezes it, `\` reaches it, D109 knows it, and a closure has it (step
  14, `17-clo-*`).
- **The tree**: `class` (its body the fields and the subs in order, the
  readers and writers made by the parser as subs of one statement each
  after their field, and `init`, a sub whose body is the fields' defaults
  as statements, for the walks), `field`, a `method` on `Sub` (`how`:
  `method`, `lexical`, `adjust`, `reader`, `writer`, `init`), and the
  expressions `methcall` (`super`, `lexical`), `new`, `curclass`, `isa`.
- **The lexer**: `A::B`, `main::f` and `SUPER::m` are one word; a word
  after `->`, `->&` or `method`, or an attribute's argument, is a name
  and nothing else (so `method x`, `$p->q`, `$p->not` are names); after a
  method's name an operator comes, as perl has it (`$p->m - 1`); `->&` is
  one token; `method NAME (` opens a signature.
- **The resolver**: before anything is read, the classes (their numbers,
  parents, fields' places, parameters, methods and `my method`s, each
  class's table inherited from its parent's, every method name's
  dispatch number) and every rule of a class's or a method's name; then,
  where a class stands, its fields in `init`, each default read with the
  fields above it in a scope of the class's own (T401, T430), each field a
  declaration of no function's (`owner` -1, its slot its place in an
  instance); then each sub of the class, seeing the fields above it, its
  `$self` declared first and read-only. `targetsOf`, `newOf`, `isaOf`,
  `selfOf`, `fnClass` and `fieldOf` are what the other passes ask.
- **The checker**: `parts` of a method call are its invocant and then its
  arguments; `calleeTargets` gives every function a call may run, and
  `calleeChanges`, `calleeDefaults`, `gives` and `changedBy` are the union
  over them; a class needs the pragma; `checkClass` checks a field's
  default where it stands, one value or a list.
- **The code generator**: every function of a class is `fn_N`, an
  `rt_code_fn` handed `self`, the place of the invocant, which its
  prologue copies into `$self`'s slot; a field is
  `RT_FIELD(self, index)`, a scalar one's a cell (`RT_CELL` of it), and a
  sub with no name captures it as it captures a `my`'s cell (D161);
  `genInit` writes a class's fields, `genNew` its constructor, and
  `curly_main` makes the core (`rt_core`) and each class, with its own
  methods in its table, before the program's first statement.
- **The runtime** (`runtime/obj.c`): `RT_TAG_OBJ`, an instance a block of
  the collector's (its class, then its fields), walked as an array is; a
  class an instance of `Class` (its name, parent, how many fields, its
  constructor, the roles it does, its method table); the core,
  `Object`, `Role` and `Class`, bootstrapped (D182: Class an instance of
  itself, Object and Role of Class, both below Object, Class doing Role),
  held in the context and marked as roots; `rt_class_new`,
  `rt_class_method`, `rt_object_new`, `rt_method` (with dispatch's three
  faults), `rt_class_maker`, `rt_class_name`, `rt_isa`, `rt_blessed`,
  `rt_reftype`, `rt_new_args`. `rt_ref_tag` and every switch on the
  references learned the tag, so D112 holds for an object everywhere;
  `ref` gives its class's name and `ref \$o` `REF`.
- **Builder's defaults** (none of them a decision; each the simplest
  answer that cannot be WRONG, and Stevan's to overturn): **a blank
  before a method's bracket is refused**, `$o->m (1)`, as before a call
  through a reference's (17-call-forms: perl takes it); `//=` and `||=`
  on a field with no `:param` are refused (perl takes them as `=`); a
  blank after an attribute's colon is refused (`: param`, which perl
  takes); a `my`, a parameter, a loop's or a catch's variable is refused
  when it takes the name of any field of its class, declared above it or
  not; a reader and a writer obey the names a method may not have, though
  perl installs a reader called `floor` (R17-02-reader-floor); a method
  name that begins with `__` or is a `v` and digits is refused; **a class
  whose first part is a package perl holds is refused** (`IO::Thing`,
  which perl takes, `17a-held-inside`), and so is one any part of which
  is one of perl's words; **`isa NAME` of a name no class has is refused**
  (perl gives false); `main::NAME(...)` is taken anywhere, not only in a
  class, and `\&NAME` in a class only as `\&main::NAME`; `__CLASS__` and
  `__CLASS__->new` are refused in a sub with no name (perl refuses the
  first, `17a-curclass-closure`); a key of `new`'s that is undef or a
  reference is D48's or D112's fault, and a number is the unknown name;
  the count of a method's arguments leaves the object out; **D76 counts
  every default of the chain as a later part of `new`'s arguments**, not
  only those above a `:param` (stricter); a lone `;` in a class's block
  is refused; `blessed` and `reftype` are named unary operators, and the
  `builtin::` spellings are refused; **the core is made by a program that
  declares a class** and by no other, so a program with none allocates
  what it did (the runtime's own tests count allocations).
- **What the build found**: nothing in the proposal, D170 to D178 or D187
  that perl contradicted; the 22 claims the build leaned on all hold
  (`briefs/claims17.py`, "building 17a"). **T440**: perl 5.42 itself dies
  of a segmentation fault on construction nested past 10,000 deep, so the
  fault test of D68's limit goes to 4,000. The oracle's reading rule
  learned a hash field (declared and filled; its reader shows the order,
  so a test with one is a `new` test, 4005), a method's hash parameter,
  and a method called `keys` (three fixtures, 75 in `t/checks/`). The
  four refusals of earlier steps that named step 17 have the messages of
  what replaced them (1925, 1927, 2118, 3505).
- **Tests**: 4000 to 4003 from `t/models/obj.py` (an object a Python
  dict, a class's methods Python functions by hand, perl's two passes
  written out), on which perl agreed once the model's own count of the
  objects a parent's `ADJUST` greeted was mended; 4004 by hand with perl's
  answers (the orders, the invocant in every shape, `SUPER`, closures over
  fields, methods named for perl's words); 4005, a `new` test, a hash
  field's reader in D27's order; 4006, two hundred thousand objects in
  cycles under a cap of 8 MB; 4007, construction nested 500 deep under
  the stress knob; the faults 4020 to 4068 from the model (the
  constructor's four and its keys, dispatch's three, the counts of a
  method, a reader and a writer, D18 of a method and of a reader, the
  freeze of a field by a loop and by a method, D112 and D107 of an object
  at twenty-four places, `recursion too deep` through construction); 4100
  to 4213, 114 refusals from a table by hand
  (`briefs/step17a-refusals.py`, each comment perl's own words, pasted by
  its `--perl`); `runtime/tests/obj.c` (dispatch, the core, an instance
  and the class blocks under the collector, a million deep and a cycle,
  the constructor's look at its pairs, every fault); three unit tests of
  the parser and the resolver; and from the breakages below, 4008 (a
  method's placeholders and slurpy parameters), 4009 (a method's list
  handed on, among arguments and by a sub and a method), 4070 (the line of
  a fault after a method call) and the refusals 4214 to 4218; and 4219 to
  4221, T441's three. **2,354 golden tests, 165 unit tests, 1,385
  statements about perl.**
- **Broken on purpose** (`briefs/step17a-mutations.py`, the runtime and
  every pass of the compiler, 98 breakages): 88 of 98 caught the first
  time. Nine were holes, closed by 4008 (a method's signature not lexed as
  one), 4009 (a method call that hands on no list, a method that gives
  none, in shapes.ts), 4070 (the line not stored again after a method
  call), and five refusals, 4214 to 4218 (`isa` after `isa`; a parent's
  field seen in a child; a method call reaching one method of its name; a
  method's list not seen by the checker; a field's default not checked).
  One nothing in the language can see, an `ADJUST` block's label (an
  `ADJUST` is called for no value and handed nothing, so no fault names
  it), and the script breaks a method's label instead. Run again whole
  with the tests added, and with three more breakages for T441's rules
  (101): all caught.
- **T441, found finishing the step, after the build's commit** (by the
  builder's successor, the first having been stopped by a restart of its
  machine): `$o isa A - 1` printed `0`, and `$o isa A < 2` and `2 < $o isa
  A` ran, where perl compiles none of them (T52 was this step's trap, and
  only `SURFACE.md` had it). `isa` has a class's name for its right side,
  so the parser took the operator after it from the left: what binds
  tighter than `isa` is refused there now, and so is a comparison of the
  row below, after it or with an unbracketed `isa` on its right (4219 to
  4221; four claims). Not a WRONG by the census's rule, perl printing
  nothing, but a program taken that is not Perl. No breakage had asked
  for it, and no test: the lesson is T107's, an operand that is not an
  expression needs its own rule for what follows.
- **The census** (`make census`, then sorted): of the 124 probes that
  waited for step 17, 7 print what perl prints, 73 are refused by design
  and moved for D19 (`bless`, `package`, `@ISA`, `->isa` and its kin), 24
  for D16: **they spell the pragma `use feature 'class'; no warnings
  'experimental::class';`**, which D16 refuses as it refuses every second
  spelling; 15 of those 24, the pragma rewritten by hand, print what perl
  prints, two fault for D18 (a method's array where one value is wanted)
  and the rest stop at other refusals, and none differs. 15 are open (a
  method chosen by a variable, modules by name), and the rest are moved
  for D13, D17 and D21, or wait for step 18. **1,307 SAME, 178 LOUD, 1,141
  REFUSED (280 for a later step, 861 open), 4 UNJUDGED, of 2,630 run,
  2,950 by design, no WRONG**, no probe left SAME.
- **Doubtful or left**: D172 makes a method that changes a field a change
  of that field's name at every call of its name, and a field is one name
  for every instance, so the walks refuse more than perl would show
  (blunt and safe, as the proposal said); `use feature 'class'` as a
  second spelling of the pragma, which a Perl programmer will write, is
  Stevan's to take or leave; the core is made only by a program with a
  class, where D182 says the runtime holds it (no program can tell);
  the census meets classes in 16 programs only, so the language's
  surface for objects is tested by its own tests and the review's
  programs more than by other people's code.
- **What 17b needs**: the roles perl as a second oracle (`CURLY_PERL_ROLES`,
  `tools/perl-roles/build.sh`, a test kind for it in `t/checks.py`); `role
  NAME { }` with `method NAME;` for a required method, `:does(...)` on a
  class and a role, composition by the algebra and its errors as
  refusals; where a role's fields go in an instance (each class's `base`
  is the place to start), and whether a role's method that names a
  role's field is compiled once or once per class; a role's `ADJUST`
  after the class's (T420); `EXPR does ROLE`; T433's rules (no
  `SUPER::` in a role, T422's rule there). The runtime's class block has
  its list of roles already (`CLASS_DOES`), and `Class` does `Role`.

#### What the independent review found (17a)

2026-11-28, a reader who did not build the step, on the tree with 16d,
19, 21 and 22 merged; `briefs/step17a-review/README.md` has the account,
its driver and its cases (`reader/`). **18,548 programs beside perl,
each with a collection at every allocation: seven findings, T730 to
T736, each mended, D300 to D304 the reviewer's defaults.**

Four are the step's own:

- **T730**: `$self->&down(...)` in `my method down` itself ran, where
  perl 5.42 dies `Undefined subroutine &D::down`: it does not see a `my
  method` in its own body. Refused (D300), as above its declaration.
- **T731**: `method hook { }`, empty and with no signature, gives perl
  the object, and its arguments, where a list is wanted; the build gave
  nothing. A fault there (D301); for nothing and for one value it runs.
- **T732**: a method, reader or writer named `_` or `SIG` was callable,
  where perl keeps both names in `main` and the call dies. Refused
  (D300).
- **T734**: `sub A::f` made the compiler write C that did not compile.
  Refused (D300).

Three were met from a class and are older than classes:

- **T733, a WRONG since step 13a**: the items of `[ LIST ]` and `{
  LIST }` were never looked at by D76's walk, and `[$x, ($x = 'y')]`
  held `x` where perl's holds `y`. `checkOrder` runs over them now
  (D302).
- **T735, a WRONG since step 8**: `substr` of two or three arguments
  is a place to perl among a call's arguments, in the list of a `for`,
  a `map` or a `grep`, and among `sprintf`'s and `printf`'s, read when
  the piece is read: `two(substr($v, 0, 2), ch())` printed what `$v`
  held before `ch`. For D76 it names its string now wherever a scalar
  variable would be named, and among a call's arguments (D303).
- **T736, taken and not Perl since step 13a**: a brace first in a
  hash's key, `$h{{ $x => 1 }->{k}}`, and first in the brackets after
  `sort`, `say`, `print` and `printf`, where perl guesses a block and
  does not compile it. Refused unless perl's guess makes it a hash
  (D304).

**What stood**: construction (the two passes, the copy at a field's
turn, the four faults and their order), `isa` beside every operator,
D172 over every way a class has of changing what an earlier part reads
(but through `[ ]` and `{ }`), the invocant read at the call, D112 for
an object under every operator of steps 3 to 22, the collector under
objects in temporaries, cycles and handles in fields, the lexer inside
a class. Tests 7000 to 7031 (`reader/tests.py`), 36 claims, 19
breakages in `step17a-mutations.py` (`"review:"`), each caught.

**What it leaves**: the usability list in the README (a `my` of a
field's name refused through the whole class; `->&` on another object
of the class; a reader of an array where one value is wanted), none
mended; T735's rule is from 55 probes of perl and not from its source,
so another operator that makes `substr` a place may be left; classes
are still not in the fuzzer.

*17b's proposal, moved from `PLAN.md` when 17b was built (2026-12-01).*

#### 17b, the proposal (2026-12-01)

Refereed by the roles perl (D181, D186), built here by
`tools/perl-roles/build.sh` and asked about 90 programs; what the
proposal leans on is a row of `briefs/claims17.py` (the `17b-` rows, and T799 to T812, `TRAPS.md`,
"Found proposing step 17b"). The questions were put to Stevan with a
recommendation each, and **he took every one** (2026-12-01: D332 to
D334). **Size**: medium, where step 17 as a whole is large: by the
workbench's `docs/MODELS.md`, one session, since 17a built nearly
everything a role needs (an instance a block of fields, a class's
table, the walks over every method of a name, the core's `Role`, and a
class's list of the roles it does, empty until now). What is new is a
pass that composes, the order of construction through roles, `does`,
and a second oracle.

##### The picture

```
role R { field, method, my method, ADJUST, method m; }
        |  :does(R, S) on a class (or on a role)
        v
compose.ts: each class gets a copy of every role it does, its sub-roles'
too, once each however many paths reach it; composition's errors are
refusals, all of a class's at once
        v
class C, an instance:  [ parent's fields | R's | S's | C's own ]
         C's table:    parent's methods, under R's and S's, under C's own
```

**A role is code to copy, not a thing that runs.** A program never calls
a role, makes one or dispatches to one; each class that does it gets its
fields and its methods as if written there, apart in one way: a role's
fields are seen by the role's own code alone. That is what the algebra's
composition is, and what the roles perl does (T808, T811).

##### What the roles perl does that the obvious build gets wrong

- **The two passes go through the roles in opposite orders** (T799):
  fields with a role's sub-roles first and the class's own last;
  `ADJUST`s with the class's own first and each role before its
  sub-roles. One walk for both is WRONG for every program whose roles
  have both.
- **A role reached by two paths is composed once** (T813, T814, D336):
  the first copy of this bullet said so of the branch, wrongly, and the
  review found the branch composed it once a path; the mended roles perl
  composes it once, where the first path reaches it, and a method that
  one path overrides and the other does not is a conflict. Copying it
  per path doubles its fields and runs its defaults twice.
- **A role a parent already does is composed again** (T802), with two
  copies of its fields: refused (D333), where agreeing would run every
  default and `ADJUST` twice.
- **A reader is not a method to composition** (T804): it resolves no
  conflict, and a class's reader beside a role's method is a conflict.
- **`does` of a string** looks for a class of that name (T805): a fault.

##### What is in, and how it is built

- **The surface** (D333): `role NAME { ... }` at the top level, its block
  a class's (D171) less `sub` and plus `method NAME;`; `:does(A, B)` on a
  class or a role, the roles declared above; `EXPR does NAME`. A role's
  name obeys a class's (D178, D177) and shares their names.
- **The lexer and parser**: `role` and `does` words of `names.ts`;
  `does` an infix operator with `isa`'s place and rule (T810); `:does`
  an attribute with a list, `, ` between names (T812); `method NAME;` in
  a role alone. The tree gains `role` (a class's shape, `does` its list)
  and `does` (an expression); `class` gains `does`.
- **`compose.ts`, a pass between the parser and the resolver** (D332):
  for each class, the roles it does, flattened in `:does` order with each
  role's sub-roles before it, once each; the checks of D333 (a role a
  parent does, `:does(R, R)`, a parameter's name twice in what a class is
  made of, a `:param` field reached by two paths); composition's errors
  (required, method and field conflicts), reported together; and a new
  class node whose body has each role's fields and subs copied in, deep
  (every node new, T819), each marked with the role it came from. Every
  role is also read once where it stands, whatever does it (D335, T815,
  T816), so its names are its place's. The resolver then sees a class,
  as at 17a, and every walk stays as it is. Nothing is mutated: the pass
  makes new nodes, its positions the role's, so a fault in a role's
  method names the role's line, as perl does.
- **The resolver**: a field is seen by the code of its own origin alone
  (the class, or one role); the instance's places are the parent's, then
  the roles' in the field order of T799, then the class's own; the
  `ADJUST`s in T799's order; a `my method` and `->&` within one origin;
  T433's rules in a role; a role's method beside the class's own of its
  name is dropped (the class's wins), and one beside a parent's goes in
  the table over it (T808).
- **The runtime** (`obj.c`): a role an instance of `Role` (D182), with
  its name and the roles it does; a class's `CLASS_DOES` filled with
  every role it does, sub-roles too; `rt_does(ctx, value, role)` walks
  the class and its parents, false for undef and a fault for any value
  that is no object (T805).
- **The second oracle** (D334): `t/checks.py` and `make oracle` take a
  test whose source declares a `role` to `$CURLY_PERL_ROLES`; `make
  doctor` checks it; the environment's setup script builds it.
- **Tests**: `same` tests by the roles perl, among them T799's orders,
  a diamond, a role of a role, a role and a parent, a closure over a
  role's field, a role's `__CLASS__->new`; `t/models/obj.py` grows by
  roles where it has the orders and the faults' edges; refusals from a
  table (`briefs/step17b-refusals.py`, as 17a's), one row a rule of
  D333; faults by hand (`does` of a string or a number); C tests of
  `rt_does`. Every 17a test stays as it is.

##### How it moves the other files

- **SURFACE.md**: the rows of D333 (done with the decisions); at the
  build, `role` and `:does` from New to In.
- **DIFFERENCES.md**: no row; roles are no loss from perl 5.42. The
  paragraph on what is decided and not built says what a reader of the
  roles perl will meet (done with the decisions).
- **LANGUAGE.md**: roles, at the build.
- **The census**: no probe has a role, perl 5.42 having none.

##### What the review of 17b found

A reader who did not write the proposal, given it, the decisions and
the roles perl (`briefs/step17b-review/FINDINGS.md`, 16 findings, 51
programs, each a row of `briefs/claims17.py`, all rerun as said), found
**six ways to be WRONG**, one ambiguity WRONG if built the cheap way,
and nine lesser things: T813 to T826. **D335** answers findings 3 to 16,
the builder's defaults for Stevan to confirm (a role read where it
stands; no name of a role's for anything else; a class's reader or
writer beside a role's method a conflict; a role over its sub-roles;
deep copies; the guard and the parent check by origin and in full).

**A role reached by two paths** (findings 1 and 2, T813, T814): Stevan
chose (c), mend the branch first (D336, 2026-12-01), in
`tools/perl-roles/` alone. **Mended** the same day: below the options,
and `tools/perl-roles/README.md`, "Curly's mending". D332(a) said such a role is composed once, which is what
the algebra says and not what the roles perl does: it composes it once a
path, so a diamond, or a role named beside one of its own sub-roles,
doubles the shared role's fields and runs its defaults and `ADJUST`s
twice (`B.f L.f B.f R.f C.f C.adj L.adj B.adj R.adj B.adj`), and with
methods alone the winner moves with the order of `:does` (`L` for
`:does(L, R)`, `B` for `:does(R, L)`, when L overrides B's method and R
does not). So composing once is WRONG, and agreeing means two copies of
state with the methods bound to the last. The options:

- **(a) Refuse a role a class reaches by two paths**, through two roles
  or through a role and one of its sub-roles, as D333 refuses one a
  parent already does (T802). Never WRONG and one rule; it loses the
  diamond, which the algebra means roles to have (a role required by
  two others, an interface done twice). Recommended by the builder,
  with (c) the way to take the diamond back later; not chosen.
- **(b) Refuse only the diamonds that can show the doubling**: a shared
  role with a field or an `ADJUST` (its own or a sub-role's), or one
  with a method that a role on one of the paths overrides. Agrees with
  perl elsewhere (`17b-diamond`), but is a rule of three parts over a
  behaviour that is a bug, each part needing its programs.
- **(c) Mend the branch**: the roles perl composes a role once however
  many paths reach it, as the algebra has it, and the patch in
  `tools/perl-roles/` is made again; then 17b agrees with it. The fix
  is in perl's `class.c`, in Stevan's code, and changes the referee.
  **Chosen** (D336).

**As mended** (2026-12-01, `tools/perl-roles/README.md`, "Curly's
mending"): a role keeps its own parts alone, and a consumer walks every
role it is made of once by identity, fields in post-order and `ADJUST`s
in pre-order; conflicts are judged by the role a slot comes from, over
every role a class is made of, so the class's field beside a sub-role's
is a conflict there too (D335's rule); a role of unit syntax is sealed
when a class composes it before its scope ends, as a superclass is. The
diamond's programs now print `B.f L.f R.f C.f C.adj L.adj B.adj R.adj`,
T800's `7`, and T814's a conflict either way. The branch's `t/role/`
gains `role_diamond.t`, which the unmended perl fails.

#### 17b, as built

**Built** (2026-12-01, on D332 to D337). **The Size line**, medium, one
session, matched the workbench's model, at its top once D335 and D336 had
added reading every role where it stands, origins and the second oracle.

- **What is in**: `role NAME { ... }`, its block a class's less `sub`
  and plus `method NAME;`; `:does(A, B)` on a class or a role; `EXPR does
  NAME`; every refusal of D333, D335 and D337, each a test. The roles
  perl (`tools/perl-roles/`, mended by D336) referees every program that
  declares a role: the second oracle (D334).
- **`compose.ts`**, a pass between the parser and the resolver (D332):
  each class's roles, every one once by identity, post-order for the body
  and pre-order for the ADJUST blocks; the method algebra by origin (a
  role's own over its sub-roles', a class's method over all, its reader or
  writer beside them a conflict, a requirement met by a method, a reader or
  a writer of the class, a parent or another role); the fields' and
  parameters' rules; then a new class whose body is each role's items,
  copied deep with `structuredClone` and marked with their origin, then
  its own; `adjusts`, the order the ADJUSTs run; `roles`, every role it
  does. And each role a class of the pass's (`role` set) standing where
  the role is written, so the resolver reads the role's code there
  whether or not a class does it (T815, T816): its unresolved conflicts
  left out, as the roles perl propagates them, its requirements unchecked.
- **The resolver**: a role's class under `roleOf`, never `classOf`; the
  class's names' rules for a role's (D333), and no method or sub of a
  role's name (T817); per origin, the fields each item sees, the `my
  method`s (`origin name`), the guard of T430 and the package a message
  names; `SUPER::` refused in a role; the ADJUSTs in `adjusts`' order;
  `isa` of a role and `does` of a class refused; each role a file slot for
  its `Role` instance. D337's two refusals: a field named in a role's `my
  method` (T827), and a field named as a file variable a default above it
  read (T828).
- **The code generator and the runtime**: each role made as the program
  starts, `rt_role_new`, an instance of `Role` (D182), before the
  classes; each class's roles put in its list, `rt_class_does`; `does`,
  `rt_does`: an object whose class or a parent does the role, undef false,
  anything else the fault `does of what is no object`.
- **The second oracle** (D334): `t/checks.py` takes a test with a line
  that begins `role` and a capital to `$CURLY_PERL_ROLES`, in `make
  oracle` and the oracle check; `make doctor` asks it what `build.sh`
  asks, and fails without it. Made to fail: a plain 5.42 under its name,
  a missing one, and an expected output changed.
- **Tests**: `same` tests 4300 to 4304 (4304 written by `t/models/obj.py`,
  which works out the orders of seven shapes from T799's rules; made to
  fail with the first pass in pre-order); faults 4310 to 4318, by hand;
  refusals 4320 to 4396 from `briefs/step17b-refusals.py`, 77 rows. 130
  `claims17.py` rows about the roles perl, all as said. Every role program
  of the claims and both reviews compiled and run against the roles perl:
  63 agree, 121 refused, 5 faults, none differs.

**What the independent review of the build found**
(`briefs/step17b-build-review/`, about 120 programs, 9 kept): two ways to
be WRONG, T827 (a role's `my method` reads another's field in the roles
perl) and T828 (a field default that named a file variable, 17a's too),
both refused by D337, and four refusals whose messages were untrue, made
true. Nothing crashed the compiler and no C failed to compile.

**What it leaves**: nothing of its own; roles went into the fuzzer the
same day (`briefs/fuzz/README.md`, "Roles": 400 programs, 121 with
roles, none WRONG; two breakages, each seen). By design (D337,
confirmed by Stevan): a role's `my method` names no field (T827), the
roles perl not being mended for it, and a role's code calls no class
method, a role knowing nothing of the classes that do it.

*17c's proposal, moved from `PLAN.md` when 17c was built (2026-12-01).*

#### 17c, the proposal (2026-12-01)

Begun from Stevan's sketch of 2026-12-01 (a class wrapping a string, an
array, a hash and a code reference, with a subclass of the hash's whose
`ADJUST` checks it). Its eight questions were put with a recommendation
each, and **Stevan took every one** (2026-12-01: D338 to D340). Every
statement here about perl is a row of `briefs/claims17.py` (T829 to
T835, `17c-copy`, `17c-new-odd`; `TRAPS.md`, "Found proposing step
17c"). **The referee is built first** (D338, `tools/repr-referee/`), so
that the adversarial review has programs to run. **Size**: medium, where
the outline above had none. By the workbench's `docs/MODELS.md`, one session:
17a built the instance's class, the table of methods, the call and the
check of an instance, and step 13 built every dereference. With the
class on the block (T829) a dereference of an instance is a dereference
as it is now and changes nowhere; what is new is a class word on one
kind of block, the places that ask a value's class, a `new` for each of
four representations, and the referee's routing in the checks.

##### The picture

```
class Stack :repr(ARRAY) { method push (@i) { push @$self => @i } ... }
        |                                     |
        | curlyc (the language)               | tools/repr-referee/translate.pl
        v                                     v (the referee, D338)
  AREF ──> array block                   package Stack {
           [ count | items | ... |         sub new { bless [@_], ...;
             class: Stack ]                          ADJUSTs, root first }
  the class is the block's (T829):         push => sub ($self, @i) {...}
  @$self, $self->[0], \@$self all as       installed at INIT (T831)
  for any array; ref, blessed, isa,      }
  reftype and ->m read the class          run by perl 5.42
```

**A class with a representation is a classic Perl package of blessed
references, spelled `class`**: `Stack :repr(ARRAY)` is `bless
[@items], 'Stack'`, and `ErrorMessage :repr(SCALAR)` is `bless \(my $s =
$msg), 'ErrorMessage'`. perl 5.42's `class` has no way to say it (T832),
and Perl has meant it since 5.000; so the referee says it the old way,
and perl does the rest.

##### Stevan's sketch, in the language

```perl
class ErrorMessage :repr(SCALAR) {
    method to_string () { return 'ERROR: ' . $$self }
}
die ErrorMessage->new("Got an error!") if $has_error;    # caught: $e->to_string

class Stack :repr(ARRAY) {
    method push (@items) { push @$self => @items; return }
    method pop () { return pop @$self }
    method peek () { return $self->[-1] }
}
my $stack = Stack->new(@items);           # a copy of @items

class Record :repr(HASH) { method get ($key) { $self->{$key} } ... }
class UserRecord :isa(Record) {
    ADJUST { die "Incomplete user\n" unless $self->has('first_name') && $self->has('last_name') }
}
my $user = UserRecord->new(%user);        # a copy; a key twice, or an odd count, a fault

class Supplier :repr(CODE) { method get { return $self->() } }
my $supplier = Supplier->new(sub () { ... });    # a new sub that calls it
```

`tools/repr-referee/t/sketch.pl` is this, whole, beside the blessed
packages written by hand that it must agree with. From the sketch, by
D339 and D340: `STR` is `SCALAR`, `throw` is a `die`, and `sub
:isa(Supplier) () { ... }` is cut (T834).

##### What perl does that the obvious build gets wrong

- **The class is the referent's** (T829): `\@$self` is the instance,
  `ref` gives the class and `==` is true. A class word on the reference
  (a new tag, `AOBJ`) would make it a plain `ARRAY`; on the block it is
  right, and every dereference stays as it is.
- **`bless $f` changes the caller's code** (T830): wrapping it (D340) is
  what makes `ref $f` stay `CODE`. The runtime's instance is a block of
  one item, the code given (the innermost, for an instance of an
  instance), and a call through it calls that code with that code as the
  reference it was called through, so `__SUB__` is the code given, as
  under `goto &$f` (T837, D341). A copy of the function and its
  captures, this bullet's first answer, makes `__SUB__` the instance.
- **`isa` of a reftype's name is true of any instance of that reftype**
  (T838): refused at the class's name (D341), which mends 17a's
  `$o isa OBJECT`.
- **`keys %$self` in a class with `method keys` is the builtin** (T831),
  without a warning under `class`, where a `sub keys` in a package warns.
  The referee installs methods once the program is compiled, so that it
  warns where `class` does; the compiler must not let a method's name
  shadow a builtin (it does not now: `method push` beside `push @x` is
  built by 17a).
- **`reftype` of a `SCALAR` instance is `REF` while it holds a
  reference** (T835), as of any scalar's reference (T242): `rt_ref`'s
  rule, kept.
- **A hash's `new` with a key twice keeps the last in silence, and an
  odd count only warns** (T833): faults (D340), found before any
  `ADJUST` runs.

##### What is in, and how it is built

- **The surface** (D339): `:repr(SCALAR|ARRAY|HASH|CODE)` on a root class,
  among its attributes, once; a subclass `:isa` a class with one has it.
  Refused: any other name in it (`STR`, `INT`); `:repr` beside `:isa`; a
  class with one and a class without `:isa` each other; `field` or
  `:does` in such a class or its subclasses; `sub :isa(...)`. Its block
  is otherwise a class's: `method`, `my method`, `ADJUST`, `sub` (D323).
- **The parser and `names.ts`**: `repr` an attribute with one name in its
  brackets; the class node gains `repr`, its own or its parent's,
  worked out where `:isa` is.
- **The resolver**: D339's refusals, each naming what was refused; no
  field places; `ADJUST`s in the order 17a has them, root first (a class
  with a representation has no fields, so perl's two passes are one).
- **`new`**: for a class with a representation, by D340: the count's
  faults (`SCALAR` and `CODE` one, `HASH` even, a key twice), then the
  block made and filled (a copy of each value, a hash's pairs inserted
  in order, the code held), its class set, then the `ADJUST`s. A
  fault in `new` names the class and what was wrong; a hash's keys have
  every hash's faults too (D341).
- **The runtime**: `rt_array` gains a class word, empty for every block
  but an instance's; the collector walks it. `ref`, `blessed`, `isa` and
  a method call read it when the value is an `AREF`, `HREF`, `SREF` or
  `CODE`; `reftype` stays as it is (T835). A method's check of its
  instance (17a's, perl's `Cannot invoke method "m" on a non-instance`)
  takes these four as well as `OBJ`. Nothing else changes: `@$self`,
  `$self->[0]`, `%$self`, `$$self` are what they are for any reference;
  `$self->()` and every call through a `CODE` value reach the code a
  `CODE` instance holds (T837).
- **The referee in the checks** (D338): `t/checks.py`'s oracle and `make
  oracle` send a test with `:repr(` in it through
  `tools/repr-referee/run.sh` (under the roles perl when it also
  declares a role, D334); `make test` runs `tools/repr-referee/check.sh`,
  the referee's own tests.
- **Tests**: `same` tests by the referee, among them the sketch, T829's
  `\@$self`, T830's `ref $f`, T831's `keys` and `push`, a subclass's
  `ADJUST`s, `__CLASS__` and `my method` in such a class, an instance in
  a class with fields, and an instance of each kind thrown with `die`;
  from the review, an empty method of each shape (T836), `__SUB__`
  through an instance and an instance of an instance, called and
  compared with `==` (T837), `isa` of a parent across a chain and of a
  class the instance is not;
  `fault` tests by hand for D340's counts and keys; refusals from a
  table (`briefs/step17c-refusals.py`, as 17b's), one row a rule of
  D339; C tests of the class word and the wrapper. Every 17a and 17b
  test stays as it is.

##### How it moves the other files

- **SURFACE.md**: the rows of D339 and D340 (done with the decisions);
  at the build, `:repr` from New to In.
- **DIFFERENCES.md**: no row; a representation is no loss from perl
  5.42, which has none. D338 to D340 are listed as saying nothing, and
  the paragraph on what is decided and not built says what 17c is.
- **LANGUAGE.md**: representations, at the build.
- **The census**: no probe has `:repr`, perl having none; the 20 that
  stop at `bless` stay refused (D19), since `bless` is the referee's and
  not the language's.

##### What the review of 17c found

A reader who did not write the proposal or the referee, given them, the
decisions and perl (`briefs/step17c-review/FINDINGS.md`, 11 findings,
its programs beside it, each statement a row of `briefs/claims17.py`),
found **one way the referee was WRONG, two ways the build would be**,
and eight lesser things: T836 to T839, and findings 4 to 9 of the
referee's scanner and words. **D341** answers them, the builder's
defaults, which Stevan confirmed the same day:

- **The referee gave an empty method the value 1** (T836): its check of
  the instance was the body's last statement. Mended, with a test of
  each shape, which goes red without the mending.
- **`__SUB__` through a `CODE` instance** (T837): the instance holds the
  code given, above, where a copy of it would print `Supplier not f`.
- **`isa` of a reftype's name** (T838) is true under perl of any instance
  of that reftype, and **17a is WRONG today**: `class OBJECT { }`, then
  `A->new isa OBJECT` prints `no` where perl prints `yes`. Refused at the
  class's name, for every name `sv_reftype` gives and `Regexp`: **built**
  at once (`REFTYPE_NAMES` in `names.ts`; `t/4770` to `t/4775`, from
  `briefs/step17c-refusals.py`).
- **The referee's scanner** refused ordinary programs, never translating
  one wrongly (findings 4 to 7): mended, `t/scanner.pl`; it accepted
  `__CLASS__` in a sub within a method and `new` on an instance (8):
  refused now, so that a build which takes them is caught.
- **A hash's undef key** (T839): every hash's faults (D341).

Its account of what held: the scanner on strings, comments, quote-like
operators, `$#` and `__END__`; line numbers; closures over the file's
lexicals from methods, `ADJUST` and a `my method`; `ADJUST`'s order and
`return`; `SUPER::`; an instance in a 17a class's field; a role beside
under the roles perl; and every way to reach an instance's block other
than through it, refused already (D110) or a copy.

##### Next

The build of 17c, on D338 to D341 (D341(c) is built already).


#### 17c, as built

**Built** (2026-12-01, on D338 to D341). **The Size line**, medium, one
session, matched: the runtime's part was smaller than the proposal's first
picture, the class on the block leaving every dereference as it was, and
the checks' part (the referee in the oracle) about as large as it.

- **What is in**: `class NAME :repr(SCALAR|ARRAY|HASH|CODE)` on a root
  class, its subclasses having it; `new` a copy of what it is given, or for
  `CODE` the code given held (the innermost, for an instance of an
  instance), then every `ADJUST`, root first; `method`, `my method`,
  `ADJUST` and `sub` in such a class; `ref`, `blessed`, `reftype` (`REF`
  of a `SCALAR` one holding a reference), `isa`, `__CLASS__`,
  `__CLASS__->new`, a method call, and every dereference of an instance;
  every refusal of D339 and fault of D340 and D341(d), each a test.
- **The runtime**: `rt_array` gains `blessed`, the class of an instance
  with a representation, set once by `rt_repr_new` and walked by the
  collector; every block is 8 bytes larger (104 where it was 96), which the
  runtime's own tests of bytes held now say. `class_value` and `class_of`
  in `obj.c` find the class of either kind of object, so `rt_method`,
  `rt_isa`, `rt_does`, `rt_blessed`, `rt_class_name` and
  `rt_class_maker` take both; `rt_ref` gives the class's name, and
  `rt_reftype` what the block is (`rt_reftype_of`); `rt_code` unwraps a
  `CODE` instance to the code it holds, so a call through it is a call of
  that code, `self` and `__SUB__` the code given (T837).
- **The compiler**: `:repr(NAME)` in the parser, its name one of
  `REPRESENTATIONS` (`names.ts`); D339's refusals in the resolver, where
  `:isa` is read; `genNew` for such a class, `rt_repr_new` and then the
  `ADJUST`s. **Found in building**: `compose.ts` rebuilds every class of
  a program that has a role, and dropped `:repr`, so that in a file with a
  role a class with a representation became a class without one, and a
  call of `Pair->new("x", "y")` faulted for an odd count, where it would
  run: kept now, and `t/4791-repr-beside-a-role.pl` holds it.
- **The referee in the checks** (D338): `t/checks.py` sends a test with a
  class whose representation is named through
  `tools/repr-referee/translate.pl`, then the oracle's perl (the roles
  perl when it declares a role), with the test's path put back where perl
  names the temporary file; `referee` runs `check.sh` in `make checks`.
  Made to fail: with every test sent to perl as it is, the seven `same`
  tests fail.
- **Tests**: `same` 4785 to 4791 (the sketch; a scalar, an array, a hash
  and a sub; mixed with a 17a class, with a `my method` and empty
  methods; beside a role), written by `make oracle` through the referee;
  `fault` 4792 to 4799, by hand (counts, a key twice or undef, not code,
  an `ADJUST` after a count fault never run); `refused` 4770 to 4775
  (D341(c)) and 4900 to 4909 (D339), from
  `briefs/step17c-refusals.py`. Every test of the step and of 17a and 17b
  under ASan and UBSan, with the poison knob and without: 306, none
  failed.

**Its independent review** (`briefs/step17c-build-review/`, a reader who
wrote neither the build nor the referee, 9 findings and 26 programs of
attacks that held) **found no WRONG**, and no crash, sanitizer or
collector finding. It found the referee reading `$self->{n} / 2` as a
pattern, loading modules a plain run has not, and calling a class's own
`isa`; three refusals whose messages were untrue (`\@$self`, which perl
makes the object itself; `isa UNIVERSAL`, true under perl; `:repr()`);
the oracle missing `class Row:repr(...)`; `check.sh` passing a test with
no words; and a fault message cutting a character in two. **D342**
mends each (T840, T841, `t/4734`, `t/brace-division.pl`); `\@$self` stays
refused (Stevan, D342(e)).

#### Withdrawn: packages as classes (step 18)

*Proposed 2026-12-01, withdrawn 2026-12-02 for step 18c (D343). Moved from `PLAN.md`, step 18, as it stood.*


*Stevan, 2026-12-01: "I was wondering if we couldn't support old style
classes by having bless return a :repr class for the ref, and have it
dispatch via the package... we've not designed packages yet, so we can
still mold that", and then: "We could restrict bless more, not allow
reblessing, etc." Not agreed; to be proposed in full with step 18, as a
sub-step after the design of packages.* Every statement about perl here
is a row of `briefs/claims17.py` (T842 to T846, `TRAPS.md`, "Found
proposing `bless` (step 18)").

**It overturns part of D19**, which cut `bless` and `@ISA` and rejected
"both object systems (two ways to do everything, and `bless` changes
what a value is after others hold it)". The proposal keeps one object
system underneath and answers the second reason by restriction.

**The picture.** Perl keeps a blessing on the referent (T829), and 17c
put a class there, `rt_array`'s `blessed` (D339). So `bless [@items],
'Stack'` makes the very block `Stack :repr(ARRAY)`'s `new` makes, its
class word set; what differs is the class object, which for a package is
an instance of `Class` (D182) whose method table is the package's subs,
built as the program compiles (a closed world, D20: no globs, so the
subs are known). A method call goes through `rt_method` as for any
object; a package's sub, called as a method, gets the invocant first.
**A package's class is a `:repr` class whose constructor is written by
hand.** No referee is needed: a program with packages and `bless` is
perl 5.42's own.

**The restrictions, each with its reason:**

1. **`bless` takes a reference made on the spot**: `bless { ... }`,
   `bless [ ... ]` or `bless sub { ... }`, checked as the program
   compiles. Nothing else holds the value as it is blessed, so neither
   D19's objection (T842) nor re-blessing (T843) can arise, and no check
   at run time is needed. A port writes `bless { a => 1 }, $class`, or
   `bless { %self }, $class` after building a `my %self`, where Perl
   wrote `my $self = {}; ...; bless $self, $class` (D8).
2. **Two arguments only**: one-argument `bless` blesses into the package
   it is written in, so a subclass's constructor that reaches it makes a
   parent's object (T844). The idiom `$c->SUPER::new(%a)` with `bless
   {%a}, $c` needs no re-blessing (`T844-super`).
3. **The class is a literal name of one of the program's packages,
   `__PACKAGE__`, or the constructor's first parameter**, which can be
   that package or a subclass of it, as D323 has `$class->new`. Not
   `ref($proto) || $proto` (T846), the line D173 drew for `$obj->new`.
4. **No `bless` into a `class` or a `:repr` class** (perl dies for the
   first, T845; the second would get around its `new`), and no package
   whose parent is a `class` (T845-isa-class), or `class` whose parent
   is a package.

**Still cut**, as D19 has them: `DESTROY`, `AUTOLOAD`, `use overload`,
`our` class data and every other package variable, `local`, `can` that
returns code, `$obj->$name`, `new Foo(...)`.

**Open, for the proposal:**

- **The parent's spelling**: `use parent -norequire, 'Base'` (a pragma,
  and so this step's), or `our @ISA = ('Base');` taken only as a
  declaration at the top of a package. One parent at first; several
  bring perl's depth-first order.
- **A `SCALAR` object**: `bless \(my $s = $v), $class`, which restriction
  1 would have to name, or none until a program needs one.
- **What is a package's class**: every package with a sub, or only one
  that a `bless` names and its parents.
- **The census** (`briefs/bless-survey/`, every one of the 187 programs
  with `bless` in it, read and compiled): 154 are perl5-son's one-line
  audit probes. With `package`, the proposed `bless`, one parent and the
  signature rewrite D17 asks of every `@_` (104 use it), **at most 87
  have nothing else that stays out**. The other 100 meet re-blessing
  (30, almost all on purpose), `DESTROY` (23), a package variable (22),
  `$obj->$method` (11), `ref($x) || $x` (7), and fewer of `can`,
  `AUTOLOAD`, `tie`, a module, `local`, the `isa` method and `use
  overload`. 165 already bless a reference made on the spot; none uses
  one-argument `bless`.
- **DIFFERENCES.md**: D19's row (`bless`, `@ISA`, `our`, ..., rated idiom,
  often) would split, `bless` and a parent leaving it, the rest staying.

### 18. Modules: 18a, the built part

#### 18a, the proposal (2026-12-02)

The outline's five questions were put with a recommendation each, and
**Stevan took every one** (2026-12-02: D344). The step is cut in two, as
17 was: **18a**, files, `use`, packages and classes across files, which
this proposes; **18d**, imports and the core modules, outlined below and
not proposed. Every statement here about perl was run under 5.42.0 on
2026-12-02 and becomes a row of `briefs/claims18.py` when the step is
built (T847 to T860; `TRAPS.md`, "Found proposing step 18a"). It was
reviewed adversarially the same day, and "What the review found", below,
amends it (T861 to T875). **Size**:
large, as the outline has it: the resolver learns that a name belongs to
a file and a package, every pass learns that a program is several files,
and the order of loading is a place a closed world can differ from perl.

##### The picture

```
curlyc -I lib -o out main.pl          perl -I lib main.pl   (the referee)

main.pl ──use Geo::Point;──▶ lib/Geo/Point.pm ──use Util;──▶ lib/Util.pm
   │                                │                            │
   └────────────── load.ts: read at compile time, depth first ───┘
                    │   (a cycle refused, each file once)
                    ▼
      files in perl's order of running:  Util.pm, Geo/Point.pm, main.pl
                    │
        compose, resolver, checker, codegen: one program
                    ▼
               one C file, one binary; nothing is found at run time (D20)
```

A file is the unit of two things: its lexicals (a `my` at a file's top
level is that file's, as in perl), and what it may name (its own packages
and classes, and those of the files it uses).

##### What is in

- **`use Name;` and `use Name::Part;`** of the program's own files. It
  stands at the top of a file, among the pragmas, after `use v5.42;`
  (D344.2). `Name::Part` is the file `Name/Part.pm` under the first
  `-I` directory that has it, in the order given (T857). Each part of
  the name begins with a capital letter and the first is not one perl
  holds (17a's rule for a class's name, and its list).
- **`curlyc -I DIR`**, any number of times (D344.1). No directory is
  searched by default, perl's `@INC` having no `.` (T847).
- **A module file** begins `use v5.42;` as a program does (D16), and
  holds what a program holds: pragmas, `use` lines, then statements,
  subs, classes and roles. Its statements run once, at perl's time: when
  the first `use` of it is reached, after the files it uses, before the
  rest of the file that used it, and so before the main file's first
  statement (T848). A trailing `1;` is a statement like any other
  (T851).
- **`package Name;`**, at most once in a file, at the top among the
  pragmas and `use` lines: every sub of the file is then `Name`'s. In
  `Name/Part.pm` the name is `Name::Part` and no other (T852, where perl
  lets it be anything). A module with subs has a `package` line, since
  without one its subs are `main`'s (T853). The main file may have one
  too.
- **`package Name { ... }`** at the top level of any file, holding subs
  and nothing else: those subs are `Name`'s. A name is declared once in
  the program, as a package or a class and not both.
- **A sub of a package**: `Name::f(ARGS)`, parentheses always (D21),
  and `\&Name::f`. A bare `f(ARGS)` is the sub `f` of the package the
  call stands in, and a refusal when that package has none, where perl
  dies at the call (T854). In a class, T422's rule is as it was: a bare
  call is refused, `Name::f(...)` is now the way to say it.
- **`__PACKAGE__`**: a string known as the program compiles; `main`,
  the package's name, or in a class the class's (T848).
- **Classes and roles in a module**, named as they like, once in the
  program. `Name->new`, `Name->m`, `:isa(Name)`, `:does(Name)` and `isa
  Name` across files are what they are within one.
- **What a file may name** (D344.3): the packages, classes and roles of
  itself and of the files it uses itself. So whatever a file's code can
  reach by name has been loaded in full before any of that file runs.
  The main file is not a module: no module names `main::f` (T850).
- **A `die` out of a module's statements**, uncaught: perl's message,
  and after it, for each `use` on the way in from the main file,
  innermost first, `Compilation failed in require at FILE line N.` and
  `BEGIN failed--compilation aborted at FILE line N.`; exit 255 (T855).
  A fault is a fault, as anywhere. `exit` exits (T856).
- **A file's name in a message** is perl's: the `-I` directory, a
  slash, and the module's path (`lib/Geo/Point.pm`), in `die`, `warn`,
  a fault and `__FILE__` (T855).

##### What is refused, each by name

| Refused | perl | Why |
|---|---|---|
| `use Name;` below a statement, or in a block | hoists it (T849) | D344.2 |
| `use Name LIST`, `use Name ();`, `use Name VERSION` | imports, or not, or dies (T851) | 18d |
| A file no `-I` directory has | dies as it compiles (T847) | named, with the directories tried |
| A cycle of `use` | runs one body before the other file's subs exist (T858) | D344.3 |
| A name of a file not used by this file: `Other::f(...)`, `Other->new`, `:isa(Other)` | works if something loaded it first; `:isa` loads it (T859) | D344.3 |
| `main::f(...)` in a module | dies at load, works later (T850) | D344.3 |
| A sub or method called `import` or `unimport`, in any file | `use` calls it (T860) | 18d |
| A sub in a module with no `package`; a `package` line not the file's name | T853, T852 | one name for one file |
| A second `package Name;` in a file, one below a statement, `package main;` | switches from there | one package to a file; a block says the rest |
| A package or class declared twice, in one file or two | merges, or `Cannot reopen existing class` (T860) | |
| A sub declared twice in a package, across blocks or files | `Subroutine f redefined`, and the last wins (T852) | D15 |
| Anything but a sub in `package Name { }` | runs it there | to be asked for |
| `Name::f` with no parentheses; `Name->f` of a package | calls it; calls it with `"Name"` first (T854) | D21; a package is no class |
| `require`, `use lib`, `FindBin`, `do FILE` | | D20; D344.1 |
| A module without `use v5.42;` first | another language | D16 |

##### What the review found (2026-12-02)

An adversarial reader, given this, D344, the traps above and perl
(`briefs/step18a-review/FINDINGS.md`): eight programs the rules above
accept and a closed world would run to another answer, and seven smaller
things; T861 to T875. Every refusal in the table can be found as the
program compiles, and the order of running, the rule for what a file may
name and the refusal of cycles were attacked and held. **The rules
above are amended by these**, each a refusal or perl's own answer:

- **A sub against a class's name** (T861): no sub `N` of a package or
  class `P` where the program has a class, role or package `P::N`.
- **`use open`** (T862, T863): in every file of the program or in none,
  and above the file's first `use Name;`. Then the one flag set as the
  program starts is perl's answer for every file. **To be confirmed by
  Stevan**: the other way is perl's own rule, the layer on from the
  line's place in the order of loading and an `open()`'s layer its
  file's, carried by the handle. Every other pragma is its file's, as
  perl has it.
- **Roles across files** (T864): a method composed into a class keeps
  the file it was written in, for its lexicals, for what it may name and
  for its position; so the loader's files and the resolver's scopes are
  there before D332's composing, or compose carries each method's file.
  `__PACKAGE__` in a role is the role's name.
- **`main::f`** (T865) names a sub of package `main`: refused in a file
  that has a `package` line.
- **The loader's refusals** (T866 to T869): a `Name.pmc`; an `-I`
  directory with a directory in it named for a perl version or an
  architecture; an `-I` directory with a file in it that perl's own
  preamble loads, compared without case (the list from a run of perl,
  kept in `names.ts`); an `-I` that is `.`, begins `./` or ends in a
  slash. A file is found when it is a regular file.
- **The `die`'s tail** (T870): each line is ended by the runtime's own
  routine for a message with no newline, so it names a handle being
  read; the status is 21b's; a `use`'s line is its `;`'s.
- **`1;`** (T871): a literal `1;` as the last statement of a module, and
  nothing else of the kind.
- **A module's lexicals** (T872): those nothing holds when its
  statements end are dropped then, and their handles closed, before the
  next file runs.
- **A package's name** (T873), wherever written: 17a's rule for a
  class's, and not `main`.
- **`Name::f(...)` and `\&Name::f`** (T874): of a package's subs alone.
- **Once by name** (T875); `__PACKAGE__->m` is `Name->m`; `__PACKAGE__`
  before `=>` or alone in a subscript is refused, perl's being the
  string.
- **The harness**: `perl -c` runs a module's statements, so D10's check
  that a `fault` test compiles is `perl -c` of each file by itself with
  its `use` lines' modules stubbed, or is dropped for a test with
  modules and said so; the choice of oracle (a role, `:repr`) reads
  every file of the test, and `translate.pl` takes each; the modules'
  directory is copied into the run's at the path the test names; a
  module called `Warned` is refused, the oracle's own.

##### How it is built

- `compiler/src/load.ts`, a pass after the parser: from the main file's
  tree, each `use` found, read, lexed and parsed, depth first; the cycle
  and the missing file refused there; its result the files in perl's
  order of running, each with its path as perl spells it. One file per
  pass, and nothing mutated after.
- The resolver's table of subs is keyed by package and name; its scope
  of lexicals starts afresh for each file; each file carries the set of
  names it may use. The C names are injective over package and name, as
  17a's are over class and method.
- Codegen runs the files' statements in the loader's order, then the
  main file's; the runtime keeps the chain of `use` positions while a
  module's statements run, for the `die`'s tail.
- Tests: a golden test names a directory of modules in a header (`#
  inc: NAME`), given as `-I` to the compiler and to perl by the oracle;
  the `# file:` header is for a program's data, not its source. Each row
  of the table above is a `refused` test from a table
  (`briefs/step18-refusals.py`); a model writes the order of loading
  (files, uses, a statement in each) against perl; breakages in
  `step18-mutations.py`.

##### How it moves the census and DIFFERENCES.md

The census is single files, so little: of its 285 refusals none names a
module of the program's own, and the probes with `package` in them
mostly want `bless` or `our`; to be measured, expected under ten.
`DIFFERENCES.md` gains rows for: no imports (until 18d), `use` only at
the top, a cycle refused, a file naming only what it uses, and one
package to a file; ratings to be given when built, each a judgement.
`SURFACE.md`'s rows 42, 50, 51 and `__PACKAGE__` and `package Name { }`
of row 52 become In at 18; row 43 and the imports of 52 move to 18d.

#### 18a, as built (2026-12-02)

Built as proposed and as the review amended it (D344, D345, D346), in one
session. `use open` was Stevan's to confirm and he took the recommendation
(D345).

- **The loader**, `compiler/src/load.ts`, after the parser and before
  `compose`: from the main file's tree each `use Name;` is found under the
  `-I` directories, read, lexed and parsed, depth first, and the program
  is one body, every file's statements together in perl's order of running
  (T848), with `files` saying where each file's are, its path as perl
  spells it, its package, the files it uses itself and the `use` lines
  that led to it. Its own refusals: a file not found, a cycle, a `.pmc`,
  `Warned`, a module's package line of another name, a module's sub with
  no package, a package declared twice, `use open` in some files or below
  a `use` (D345); and `incFault`, what is wrong with an `-I` directory
  (T866 to T869, D346(a)), which reads directories through `Files`, the
  file system as the driver gives it.
- **Positions carry their file** (`Pos.file`, a module's number), so a
  refusal names the module's path and every pass knows whose a node is.
- **The parser**: `use Name;` (a capitalised name that is no pragma),
  `package Name;` and `package Name { subs }`; a sub of a package has its
  whole name, `Util::twice`, from the parser on, and a bare call or `\&`
  is given the name of the package it stands in, so the resolver's one
  table of subs needed no second key; `__PACKAGE__` a string; a module's
  last `1;` skipped.
- **The checker** reads each file's top by itself: `use v5.42;` first,
  its pragmas, its `use` lines and its package line; a class needs its
  own file's `use experimental 'class';`.
- **The resolver**: a scope of file variables for each file; a role's
  method or default composed into a class of another file is read against
  the role's file (T864), which the review said D332's order would get
  wrong and which came down to two lines, the copies carrying their
  positions; one `@ARGV` and `%ENV` for the program; `sees`, the rule
  that a file names what it uses itself, asked wherever a sub, a class or
  a role is named; `dropped`, each module's variables that no sub names
  (T872).
- **The code generator**: a statement's line carries its file's number
  above its 32 bits (`lineAt`), so every `cx->line = N;` already written
  said the file too; each file's statements in the loader's order, a
  module's between `rt_uses` of its chain of `use` lines.
- **The runtime**: `RT_FILE` and `RT_LINE` take a line apart; an
  uncaught `die` under a chain of `use` lines writes perl's two lines for
  each (T855, T870), naming STDIN as a message does, and faults where a
  file's handle that gave a line is alive (D279).
- **The driver**: `-I DIR`, and a refusal in a module named by its path.
- **The harness**: `# inc: DIR ...` in a golden test, given to the
  compiler by `t/run.sh` and to perl by `t/checks.py`, which copies the
  directories into the run's; a test with modules is run with perl's
  warnings marked in place of `perl -c` (D346(f)); a refusal or a fault
  may name a module's file; the roles perl referees a test whose module
  declares a role.

**Tests**: 105 golden tests, t/6700 to t/6804, written from a table
(`briefs/step18-tests.py`): 20 `same`, 9 `dies`, 1 `warns`, 3 `fault`
and 72 `refused`, each with its modules in a directory of its own. 46
claims about perl (`briefs/claims18.py`), all as said. 70 breakages
(`briefs/step18-mutations.py`), all caught; three were not at first, and
each was a test missing or code that could not be seen to matter: a
package block that ended the file's package, a main file's last `1;`,
and a collection as a module ended, which was taken out (D346(e)). Six
unit tests of the loader over a file system that is a table
(`compiler/tests/load.test.ts`). Every program of the review
(`briefs/step18a-review/`) run through the built compiler: each the same
as perl, refused, or a fault; the one that differs is D67's standing
exception, perl's warning at 100 calls deep in a module with no `no
warnings 'recursion'`.

**Not as proposed**: the `use` line asks only capitals of its name
(D346(d)); `__PACKAGE__->m` is refused and `__PACKAGE__ =>` is in
(D346(c)); a package `Geo::Point` beside a sub `Point` of `Geo` is not
refused (D346(b)); a read handle a module lets go is D279's fault in a
later message, as at a block's end, where the review asked for perl's
answer (D346(e)); the model of the order of loading was not written,
the table's tests of it being perl's own output for five shapes (a
chain, a diamond, a module twice, two directories, a module's own subs
below their use).

**The census** moved by nothing: its probes are single files, and the
programs with `package` in them want `bless` or `our` first.

**The independent review of the build** (`briefs/step18a-build-review/`,
a reader who wrote none of it, about 330 programs held to perl): no
crash of the compiler, no warning on the generated C, no sanitizer
finding, and three programs that ran to another answer than perl's,
each mended and a test (T876 to T878, D346(h)): a package's sub named as
a class (T407's refusal had become a comparison of whole names, and the
sub's was `Mm::Kk`); files perl's preamble looks for that `%INC` never
showed, and the `.pmc` of any of them; a thousand `use` lines deep. It
found the counts of tests here wrong, and a sentence of `LANGUAGE.md`
about a module's handle that the fault's own words contradicted; both
mended. Held: the order of running over 60 random graphs and a chain of
120, the tail in 45 shapes, lines and files in 70, the variables let
go, 57 odd package names, classes and roles across files, the rule for
what a file names, 28 spellings of `-I`.

**Left**: 18d, imports and perl's own modules. A module with `:repr` has
no referee. `examples/` is one file each still, and stays so: the ports are what
`BENDS.md` and the decisions describe (D347). Imports wait until after
the types (D347).

### 19, 20. Regexes

Referee: perl. Size: large, twice.

Matching, then substitution, `split`, `tr` and `qr`. The pattern is
compiled by the compiler into a program the runtime's matcher runs, a
backtracking matcher with perl's order of trying. Decides: the subset
(`SURFACE.md`); `$1` or only returned and named captures; a step limit
on backtracking, since a regex is the one place a small program can
run for ever by accident. Traps: T66, T67.

**Step 19, matching, proposed 2026-11-27, by Fable 5.2, working alone
overnight in a worktree of its own (branch `step-19`) while step 17a is
built on `main`, under Stevan's standing instruction ("I pre-approve
all your recommendations, so do not ask me for confirmation and just
keep building"): each question below is answered by its
recommendation, recorded as D225 to D240, each the builder's and his to
overturn.** Step 20 (substitution, `split`, `tr`, `qr`) is not
proposed here. Every statement about perl below was run under 5.42.0
and is a row of `briefs/claims19.py`, which `claims.py` reads; the
traps found writing it are T540 to T555.

**The size.** The outline says large, and by `MODELS.md` it is: a
second small compiler in the compiler (a pattern's parser, its
refusals and its code, `compiler/src/regex.ts`), a matcher in the
runtime (`runtime/regex.c`, with perl's own tables for `\d`, `\w` and
`\s`), and one new node that every walk has to see. It is cut in
three, each green and committed: **19a** the matcher, `=~` and `!~`
as a test; **19b** captures, a match where a list is wanted; **19c**
`/g` where a list is wanted.

**The census**: 226 probes are refused today with "later 19": 190 at
`=~`, 23 at `split`, 13 at `s` or `tr`. Most of the 190 use `$1`,
`s///` or a variable in the pattern, which this proposal does not take
in; the account will say how many move.

#### The picture

**A pattern is a program, known when the program compiles.** The
compiler reads it, refuses what is outside the subset with a message
that names it, and writes it as a row of instructions, a constant of
the generated C. The runtime has one matcher, a backtracking machine
that tries the alternatives in perl's order (leftmost first, then the
first alternative, then the greedy count before the shorter), so that
the match found is perl's and what each group captures is perl's. A
match makes nothing on the heap until it is over, and then only the
strings of its captures.

What is hard here is not the machine but **what perl does that a
plain backtracking machine does not**: a group that captures inside
a repeated group is kept or forgotten by rules of perl's own (T540);
`/i` folds characters past ASCII to ASCII letters, one to two (T546);
`\w` and `\s` are Unicode's (T545); `$` interpolates when a name
follows it (T550); `$1` lives on past a failed match and past the
block (T554). Each is either matched exactly or refused.

#### The language at step 19

- **`EXPR =~ /PATTERN/FLAGS`** and **`EXPR !~ /PATTERN/FLAGS`**, also
  written `m/.../`, `m{...}`, `m(...)`, `m[...]` and `m<...>`, the
  bracket hard against the `m`. The left side is one value, made a
  string as `.` makes one (D48, D112 and D36's faults there). The
  right side is a pattern and nothing else.
- **Where one value is wanted** a match is a boolean (D47): `"a" =~
  /a/` is `1`, a failed one the empty string. `!~` is its opposite,
  and always one value.
- **Where a list is wanted** (19b) a match with no group is `(1)` or
  `()`; with groups it is what each captured, undef for a group that
  took no part, or `()` when it fails (T548). So `my ($k, $v) = $line
  =~ /^(\w+)=(.*)$/;`, `say $s =~ /(\d+)/;`, a `map` block.
- **`/g` where a list is wanted** (19c): every match from the start,
  left to right, each one's captures or, with no group, what it
  matched; after a match of no length the next may not be of no length
  where it ended (T544).
- **The pattern**: characters, a character past ASCII under `use utf8`
  too; the escapes of a double-quoted string that are characters
  (`\n \t \r \f \e \a`, `\xHH`, `\x{...}`, `\o{...}`,
  `\N{U+...}`), a backslash before punctuation; `.`; `[...]` and
  `[^...]` with characters, ranges and `\d \w \s \D \W \S` in
  them; `\d \w \s \D \W \S`, **matching exactly perl's
  characters**, Unicode's for every string (T545, T67; the tables are
  perl's own, generated); `^ $ \A \z \Z \b \B`; `* + ? {n} {n,}
  {n,m}`, each lazy with a `?` after it; `(...)` and `(?:...)`; `|`;
  `\1` to `\9`, a group already closed. The flags **`i m s x g`**.

#### What is refused, and what faults

Refused (a construct outside the subset is a refusal that names it):

- **A variable in a pattern** (D229): a `$` that is not last, or
  before `)` or `|`; any `@`; `\Q...\E` and the other case escapes.
  A string interpolated as a pattern is cut already (SURFACE).
- **The empty pattern** (T66), and **a pattern alone**, `/x/`
  matching `$_`: write `$_ =~ /x/` (D85).
- **`/g` where one value is wanted** (`pos` is cut), and with `!~`.
- **What perl warns of or dies at**: an unknown escape, `\0` and
  octal, a backreference to a group that is not closed before it, a
  quantifier on nothing or on a quantifier, `{n,m}` with n > m, `{,n}`
  and blanks in a quantifier's braces (T542), a `{` or `}` that is no
  quantifier's, a range backwards or of a class, `]` first in a class,
  `[` in one, a quantifier on what can match the empty string (T552,
  and it is how the machine is kept from looping), `!` unbracketed
  before the left side (T547), an array, a hash or a list on the left
  (T547).
- **What is not in the subset yet**: lookaround, possessive
  quantifiers, `(?flags)`, `(?#...)`, named captures and `%+`, POSIX
  classes, `\p{...}`, `\h \v \R \N \X \K \G`, `\g` and
  `\k`, the flags `a u l n p o xx`, and `e r c` (step 20 has `s///`).
- **A group that captures inside a repeated group** (D231, T540),
  unless it is itself the repeated thing and holds no other group:
  `(\d+)?` and `(a|b)*` are in, `(?:(\w+),)*` is refused.
- **Delimiters other than `/` and the four brackets** (T541: perl
  makes an escaped `|` a metacharacter when `|` is the delimiter), and
  a backslash before a bracket's own closing bracket.
- **`$1` and its kin** (D228): `$1`, `$&`, `` $` ``, `$'`, `@-`,
  `@+`, `%+`.

Faults:

- **`/i` on a string with a character past ASCII** (D230, T546): perl
  folds by Unicode's tables, one character to two.
- **A match that takes more than 10,000,000 steps** (D232): `pattern
  match too long`, where perl's own shortcuts may finish at once (a
  fault test asks perl for nothing it cannot finish).
- What a value made a string faults with already: undef, a
  reference, a whole Num from 10^15.

#### What perl does that the obvious build gets wrong

| | | |
|---|---|---|
| T540 | `"ab" =~ /(?:(a)\|b)*/` | `$1` undef: perl forgets a group's value when a later time round takes another branch; `"aba" =~ /^(?:(a)\|(b))+$/` keeps both |
| T541 | `"ab" =~ m\|a\\\|b\|` | matches: the escaped delimiter is `\|`, alternation |
| T542 | `"aa" =~ /a{ 2 }/`, `"aaa" =~ /^a{,3}$/` | both match: blanks in braces, `{,3}` is `{0,3}` |
| T543 | two scalar `$s =~ /X/g`, then a list one | the list one starts where they left off |
| T544 | `"aab" =~ /a*/g`, `"ab" =~ /x*\|a/g` | `("aa", "", "")`, `("", "a", "", "")` |
| T545 | `"\xe9" =~ /\w/`, `"\xa0"`, `"\x0b"` and `"\x85"` `=~ /\s/` | all match, under `use v5.42` |
| T546 | `"\x{212A}" =~ /k/i`, `"\x{17F}" =~ /s/i`, `"\xdf" =~ /ss/i` | all match |
| T547 | `!$x =~ /a/`, `@a =~ /1/` | warnings: a precedence problem; the match acts on `scalar(@a)` |
| T548 | `my @l = ("a" =~ /b/)`, `("a" !~ /a/)` | `()`, and `("")`: `!~` is one value always |
| T549 | `"a\n" =~ /\n^/m`, `"a\n" =~ /$/g` | no match: `^` under `/m` is not after the last newline; two matches |
| T550 | `"a" =~ /a$\|b/`; `my $n = 5; "5" =~ /^$n$/` | an anchor before `\|`; `$n` is the variable |
| T551 | `/(a)\2/`; `"b" =~ /(a)?\1b/` | dies as it compiles; no match |
| T552 | `/(?:\b)*/` | warns, `matches null string many times` |
| T553 | `"b" =~ /(a*)?b/` | `$1` is the empty string |
| T554 | `if ("a" =~ /(a)/) { } "b" =~ /(x)/; say $1;` | `a`: `$1` outlives its block and a failed match |
| T555 | `("a" x 60) . "b" =~ /^(?:a\|aa)*$/` | false at once: perl's own shortcuts |

#### The questions, each answered by its recommendation

- **D225, the cut.** 19a, 19b, 19c as above. Rejected: one step (too
  large to review at once); step 20's constructs with it.
- **D226, the subset**, as listed. Backreferences are in (they cost
  the machine one instruction). Rejected for now: lookaround and
  possessive forms (more machine, few probes), named captures (they
  come with `%+`, step 20).
- **D227, the delimiters**: `/`, and `m` with a bracket. Rejected:
  every delimiter perl takes (T541).
- **D228, captures**: only the list a match gives where a list is
  wanted. Rejected: `$1` as perl has it (T554: dynamic scope, and a
  failed match leaves the last one's); `$1` only in the block of an
  `if` whose test is the match (machinery, and a later step can add
  it without changing anything here); `%+` (with named captures).
- **D229, no variable in a pattern**. Rejected: `\Q$x\E` as literal
  text (useful, and `index` does it; it comes with `qr` at step 20).
- **D230, `/i` is ASCII's**: a character past ASCII in a pattern under
  `/i` is refused, and a match under `/i` of a string that holds one
  is a fault. Rejected: perl's folding tables (one to many, T546).
- **D231, what the machine never has to decide as perl does**: a
  quantifier on what can match the empty string is refused, and so is
  a capturing group inside a repeated group unless it is the repeated
  group, with no group inside it (T540). Rejected: copying perl's
  `CURLYX`/`WHILEM` rules for the lost captures.
- **D232, the step limit**: ten million steps of the machine (each
  instruction run), counted over one match operation, `/g`'s whole
  list included; past it the fault. Rejected: perl's shortcuts (a
  super-linear cache, the longest fixed substring); no limit.
- **D233, `/g` only where a list is wanted**; not with `!~`. `pos`
  and `\G` stay cut.
- **D234, what stands left of `=~`**: one value, not an array, a
  hash or a list, and no `!` before it unbracketed (T547).
- **D235, what a match is worth** (T548): a boolean where one value
  is wanted; where a list is, as above. A match with two groups or
  more, or with `/g`, is list-shaped (D18), so a sub that gives one
  back faults where one value is wanted; one with fewer is a value or
  none there, as `()` is.
- **D236, the limits of a pattern**: a count is at most 32766; a
  pattern's program at most 100,000 instructions.
- **D237, `/x`**: blanks and `#` comments between the pieces of a
  pattern, outside a class; `\ ` and `\#` are themselves. The five
  characters past ASCII that perl's `/x` also takes for blanks are
  refused in any pattern.

#### What has nothing to choose

The order of trying is perl's, and a backtracking machine has it:
leftmost start, alternatives left to right, a greedy quantifier the
most first and a lazy one the fewest. `^ $ \A \z \Z` and `/m`, `/s`
are perl's definitions. `.` is one character, a code point, not a
grapheme. A match's left side is worked out before anything else in
it, and the match makes copies: a group's value is a new string, so a
match names nothing for D76 and is read once.

#### Tests

A model, `t/models/rematch.py`: a backtracking matcher of its own in
Python, over the subset, writing programs of matches with their
expected output (5100 on); the oracle holds perl to it. Fault tests
at each edge (5300 on): `/i` past ASCII, the step limit, undef and a
reference on the left. Refusals from a table by hand (5400 on,
`briefs/step19-refusals.py`). The evidence beyond tests:
`briefs/step19-review/patterns.py`, random patterns and subjects run
under perl and the compiler, many thousands of each, kept with what
it found.

#### How it moves the other files

`SURFACE.md`: the regex rows say what is in, what is cut (`$1` and
named captures stay later; the delimiters); `=~` and `!~` In.
`DIFFERENCES.md` gains: no `$1` (habit, often), no variable in a
pattern (habit, often), `/i` faults past ASCII (accident, sometimes),
a group inside a repeated group (accident, rarely), the step limit
(a guess: accident, rarely). DESIGN's open item 11 is settled by D228.

#### What the review found

No fresh agent could be spawned in the session that built this step,
so the review was the builder's own pass, kept apart from the build: a
generator of random patterns and subjects, held to perl
(`briefs/step19-review/patterns.py`, after 11a's and 13d's). Each
pattern is drawn from a grammar a little wider than the subset, read by
`regex.ts` itself to see whether it is taken, and every pattern taken
is matched under perl and compiled, where a list is wanted, where one
value is, and with `!~`, stdout and stderr compared. Its first runs
found **two shapes where perl warns or dies and the compiler took the
pattern**: `{n}?`, a useless greediness modifier (T556), and `--` first
in a class, a range from `-` (T557). Both are refused (D238). Nothing
printed what perl does not. After them, 10,000 patterns, 4,824 of them
taken: **none differs** (`briefs/step19-review/outputs.txt`). The
model, `t/models/rematch.py`, is a second matcher, written apart from the
runtime's, and agrees with perl on all of its four programs. The build
found two places where the proposal was stricter than perl's reading
needs (T558, T559), and D238 gives them back.

#### What the independent review found

**2026-11-28, by a reader who did not write the step** (Fable 5.2, a
second agent; `briefs/step19-review/README.md` has every finding with
its program and both outputs, and D239 what was done). Its tools are
kept beside the builder's: `differential.py`, a generator with a wide
grammar (every construct of the subset and well past it, subjects
sampled from the pattern and then spoiled, ASCII and Unicode), which
puts every pattern to the compiler's whole front end and to perl and
runs the ones both take, compiled and under perl; `pasts.py`, which
asks perl of each taken pattern with its subject kept as bytes and as
UTF-8; `counts.py`, which holds perl to Python's `re` over one family;
`folds.py`, `/i` at the edge of ASCII.

**Four programs printed what perl does not**, all refused now:

- **`"1" =~ /a/ ** 2`** (T561, by hand): `**` binds tighter than
  `=~`, so perl matches the pattern against `$_` and raises that. The
  parser had read `(... =~ /a/) ** 2`.
- **`/[\N{U+41} ]/x`** (T567, the generator): after `\N{U+...}` perl
  skips a blank under `/x` even in a class.
- **`/x??\x{100}|.+/g`** (T569, the generator, once in 300,000
  matches): perl's answer goes by how it keeps the subject, as bytes
  or as UTF-8, a bug of its own; a string here has no past.
- **`/b+&(?:a{2}){2}/`** (T570, the generator, once in 700,000): perl
  5.42 says no to a string the pattern matches, its optimiser looking
  for the wrong string. `counts.py` then found 714 such patterns in
  20,000 of the family, every one refused by the rule.

**Six shapes perl warns of or dies at, which the compiler took**
(T560, T562 to T566): a `!~` match on the left of a match; `\x` and
one hex digit before anything; `$#` under `/x` (D238 had it for an
anchor and a comment); a count with a leading zero; a class that
looks like a POSIX class without its brackets; a negated class that
leaves no character.

**What stood**: the match as an expression. Where a list and where one
value is wanted (arguments, where a failed match is no argument at
all; `return`, by the caller; `? :`, `||`, `push`, `map`, `grep`,
`sort`, a slice, a hash's braces), what binds tighter and looser than
`=~`, every kind of left side, the slash that divides and the slash
that begins a pattern, `m`, `s`, `y`, `tr` and `q` as keys: about 190
programs by hand, each the same as perl or a refusal or a fault, and
kept as tests 5500 to 5502. And the matcher: after the fixes, of
321,432 pairs of a pattern and a subject run compiled and under perl
(40,179 patterns taken, of 79,000 drawn), 321,392 are the same and
the other 40 are five patterns that fault at the step limit: none
differs.

**For Stevan, nothing changed** (D239's note, T568): the step limit
is met by plain patterns. A failing match that begins with a repeat
is quadratic in this matcher, and faults on a run of about 2,250
characters (`/x+y/`, `/\s+$/`); and the limit does not grow with the
string, so `/(\w+)/g` faults on four megabytes of words. Among random
patterns over subjects of sixty characters it is rare (five patterns of
40,179). Also stricter than a Perl programmer will expect, none
new: `if (my ($k, $v) = $s =~ /.../)` (D78: a list assignment is a
statement), `while ($s =~ /x/g)` (D233), `a+ ?` under `/x` (perl
takes the blank; the message says perl does not compile it, which is
wrong), `m /a/` with a blank.

Tests: 5469 to 5497 refusals from a table by hand
(`briefs/step19-review/review-refusals.py`), 5500 to 5503 `same`
tests with perl's answers; claims T560 to T570 and six more.
`t/models/rematch.py` drew three patterns T570's rule refuses (a `{2}`
in a group repeated twice or more; perl had them right, nothing of any
length standing before): the model leaves that shape out now and was
run again, three lines of 5100, 5102 and 5103 changed and no expected
line. The review's rules were each broken on purpose
(`briefs/step19-mutations.py`, the thirty named `review:`): 29 of 30 caught the first time. The hole: no test had a count of a string of two characters (`(?:a)` is the character itself to the parser, so the rule's reading of a group was never run); 5497 closes it, and that breakage, run again, is caught. The other 29 were not run a second time.

#### 19, as built

**Built 2026-11-27, 19a to 19c together, by Fable 5.2 under Stevan's
standing instruction.** D225 to D237 as proposed, and D238.

- **The lexer** (`lexer.ts`): where a value may begin a `/` begins a
  pattern, and so does `m` with a bracket hard against it (`m` with any
  other delimiter is refused, D227); the token is `match`, with the
  pattern as written, where it begins, and its flags. perl's end is
  found first, a backslash taking the character after it, brackets of
  the delimiter's kind nesting. After a match token an operator comes.
  `$1`, `$&`, `` $` `` and `$'` are refused there, by name (D228).
- **The parser**: `=~` and `!~` are in perlop's row; the right side is
  a `match` token or a refusal, the left side one value with no `!`
  before it (D234), and the pattern is compiled there. The node is
  `match` (`subject`, `negate`, `regex`). A pattern alone is refused.
- **`compiler/src/regex.ts`**: the pattern's parser, its refusals, and
  its program: `CHAR`, `CHARI` (an ASCII letter under `/i`), `ANY`,
  `ANYNL`, `CLASS` (a row of ranges and which of perl's classes, a
  class under `/i` given each ASCII letter's other case), the anchors,
  `SPLIT` (the alternative not taken first), `JMP`, `SAVE`,
  `BACKREF`/`BACKREFI`, `MATCH`. A count is written out: `x{2,4}` is two
  `x` and then two nested optional ones, `x*` a loop; with no quantifier
  on what can be empty (D231) the loop always moves on, so it needs no
  check of its own.
- **The walks**: a match is its subject's for every walk (`parts`,
  `children`, the resolver), names nothing of its own and folds to no
  constant; `/g` where one value is wanted is refused in
  `checkOneValue`; `shapes.ts` makes a match of two groups or more, or
  with `/g`, list-shaped (D235).
- **The generated C**: the program is a constant at the top of the
  file, as a string literal is (`static const rt_regex reN`); where one
  value is wanted `rt_match` or `rt_match_not`, a boolean; where a list
  is, `rt_match_list` into the list being built.
- **`runtime/regex.c`**, which rt.c includes: the machine, with a
  stack of its own (malloc'd, freed before anything is made, and before
  the step fault), captures put back as it backtracks, the step count
  over the whole operation (D232); `/i` faults on a string past ASCII
  before it starts (D230); the strings of the captures are made last,
  one allocation each, straight into the list, which is in a slot.
  **perl's tables for `\d`, `\w` and `\s`** (71, 796 and 10 ranges,
  Unicode 16.0.0) are written into it by `briefs/step19-tables.py`,
  which asks perl 5.42 about every character.

**The builder's defaults**, each Stevan's to overturn: a backreference
may be to a group in another alternative (it then matches nothing, as
perl's does); a count of `{0}` is taken; the step limit counts every
instruction the machine runs, ten million; `m` before `,`, `=` and the
other characters perl takes for a delimiter is refused as a
delimiter, where `$h{m}` and `m =>` are the word.

**Tests**: 5100 to 5103 from `t/models/rematch.py` (a matcher of its own,
over an alphabet whose classes it writes down: 880 matches); 5200 to
5202 by hand with perl's answers; the faults 5300 to 5308 (`/i` past
ASCII where one value and where a list is wanted, the step limit alone
and in a `/g`, undef, a reference and a whole float on the left, D18's
fault for a sub that gives back a match of two groups, an undef capture
printed); 5400 to 5468 refusals from a table by hand
(`briefs/step19-refusals.py`); `runtime/tests/regex.c`, the limit at
its edge (ten million steps match, one more faults) and a match over a
million characters.

**The census** (`make census`, then sorted): of the 226 probes that
waited for step 19, 11 are SAME, 1 LOUD, 72 refused by design and moved
to `by-design/` (36 for D228, `$1`; 17 for D92, `$1` in a string; 7
for D233, `pos`; the rest behind other decisions), 133 wait for step 20
(`s///`, `split`, `tr`, now refused as the word by the lexer), and the
rest for other steps or open: **1,312 SAME, 179 LOUD, 1,160 REFUSED
(353 for a later step, 807 open), 4 UNJUDGED, of 2,655 run, 2,925 by
design, no WRONG**. One probe left SAME on the first run
(`son-audit/f/c60.pl`: `{m=>...}`, where `m` before `=>` had been taken
for a pattern); the lexer was mended and 5202 holds it.

**Broken on purpose** (`briefs/step19-mutations.py`, the matcher and
every pass): 65 of 71 caught the first time; the six holes (`$` and
`\A` under `/m`, `\n` in a pattern, `$` under `/m` read as `$`, a
backreference under `/i`, a capture's count of characters) are closed
by 5202. Run again, every breakage: 71 of 71 caught.

**Doubtful or left**: the evidence's grammar is small (an alphabet of
a dozen characters, depth two), and a quantifier on what can be empty
is about a third of what it draws, all refused; the `\d \w \s` tables
are perl's at the time they were written, and a perl with another
Unicode would need them written again (`claims19.py` holds T545 and
T67 to the characters it names); `/i` faulting on any character past
ASCII is blunt, and a narrower fault (only where a fold could differ)
is possible; `$1` waits for a proposal; step 20 has `s///`, `split`,
`tr`, `qr` and named captures.

#### The step limit, a proposal

**2026-11-28, by Fable 5.2, a third session on the step, under Stevan's
standing instruction** (each recommendation recorded as a decision,
D240 to D244, his to overturn). It takes nothing into the language and
moves no construct in `SURFACE.md`; it changes when a match faults.

**The problem** (T568, the independent review's): the matcher of "19,
as built" tries every start and, from each, every length, and stops at
ten million steps. So a match that fails after a repeat is quadratic,
and faults on a run of some thousands of characters; and since the
limit is a constant it is a limit on the string too. With the tree
before this proposal (`briefs/step19-limit/measure.py --tree`; the
subject is built with `x`, time and most resident memory are of the
whole program, a string of ten megabytes itself 11.5 MB):

    pattern, subject                  10 KB    100 KB   1 MB     10 MB
    /x+y/ on x...                     fault    fault    fault    fault
    /\s+$/ on blanks and an x         fault    fault    fault    fault
    /.*b/ on a...                     fault    fault    fault    fault
    /^a*$/ on a...                    1        1        1        fault (62 MB held first)
    /needle/ on hay ... needle        1        1        1        fault
    /(\w+)/g on words of four         2000     20000    200000   fault
    /(?:a|b)*c/ on abab...            fault    fault    fault    fault
    /(a+)+b/ on a...                  fault    fault    fault    fault

perl answers every one of them, in at most 0.7 seconds. And the
review's second note: the machine's stack is malloc'd outside the cap,
sixteen bytes a frame, a frame a character for `a*`: 62 MB held when
`/^a*$/` faults on ten megabytes, with no `CURLY_HEAP_CAP` to stop it.

**What was weighed.**

1. *A limit that grows with the string* and nothing else. It lets
   `/needle/` and `/^a*$/` through and leaves the first three rows
   quadratic: `/x+y/` on a megabyte is 10^12 steps, which a limit
   either stops (the fault again) or lets run for an hour. Not enough
   alone; taken as a part (D244).
2. *perl's facts about a pattern*: a string every match must hold
   (fail at once without it, start only where it can be reached), a
   least length, an anchored end. These are what make perl answer
   `/x+y/` at once, and they are where perl 5.42 is wrong (T570: it
   works the string out wrongly for a count inside a repeated group).
   Each is an analysis of the pattern that must be exactly right for
   every construct, now and as step 20 adds constructs, and each mends
   some shapes and not others: `/x+y/` by its `y`, but not `/\s+$/`,
   nor `/(?:a|aa)*$/`, nor `/(x+)+y/` on a string that has a `y`.
   Turned down, but for the two that are one comparison each and no
   analysis (D242).
3. *A matcher that does not backtrack* (Pike's, or a DFA). Linear by
   construction for patterns with no backreference. But it is a second
   engine: backreferences still need the first, so both must be kept,
   and both must give perl's leftmost match by perl's priorities with
   perl's captures, the one by construction and the other by an
   argument; a test would have to hold the two to each other for ever.
   Turned down.
4. **Recommended, and taken: the backtracking machine remembers where
   it has been** (D240). It is the same machine, trying in the same
   order, so the first way that matches is the same way and its
   captures the same; it only declines to try again what it has seen
   fail. With no backreference in the pattern, whether the rest of the
   program matches from a place of the program and a place of the
   string does not depend on how the machine came there. So: the
   compiler puts a `MARK` at every place of the program that more than
   one way leads to (after the last of a row of alternatives, at the
   top of a loop, after a count's optional part); the machine keeps a
   bit for each mark at each byte of the subject, sets it on coming
   there, and fails at once on coming there with it set. Every other
   instruction is then run at most once at each byte, and **a match
   takes time in proportion to the pattern's size times the string's
   length**: the bound is perl's own in the cases perl is quick at, and
   better than perl's in some it is not (T574).

**What breaks "the same place, the same answer", and what was done.**

- *A backreference* reads a capture, and captures differ by the way
  taken: `"abcab" =~ /^(a|ab)(?:b|x)?c\1$/` is 1, and a machine that
  remembered would say 0 (T572). A pattern with a backreference is
  matched with nothing remembered, as before.
- *The rule for a `/g` match of no length* (T544: not again where the
  last one ended) makes a place fail that would match under another
  start. It only ever does so at the byte the search began at, at the
  first start; every later start is past that byte and never comes
  back to it. So what is remembered within one search is sound.
- *From one match of a `/g` to the next* the memory is kept, but for
  one byte: what was tried past the end of the match failed (it is not
  on the way that matched, and the machine tries depth first), what
  lies before the end is not come to again, and what was tried at the
  end itself may have been on the way to the match, so it is forgotten
  (T573: `"baa" =~ /a*/g` is three matches, and without the forgetting
  two).
- *Captures, lazy quantifiers, counts*: nothing. A capture is put back
  as the machine backtracks, as before; a lazy loop is the same loop
  with its two ways in the other order; a count is written out, each
  copy with marks of its own.
- *A loop that does not move* would come to its own mark with its
  first visit still under way. There is none: a quantifier on what can
  be empty is refused (D231).

**And with it:**

- **A run** (D241). `X*` and `X+`, greedy, X one character (a
  character, `.`, a class), was a `SPLIT`, X and a `JMP`: a frame of
  the stack a character. It is one instruction, `RUN`, that takes as
  many as there are and pushes one frame, the first and the last place
  it may give back; a failure after it gives back one character and
  tries again. The order is the same (the most first), the stack is
  one frame however long the run, and a run has a mark, set at every
  place it passes, so that a run begun inside a run that failed stops
  where that one had been.
- **Two skips of starts** (D242), each one comparison: a program that
  begins with `^` (not under `/m`) is tried at the string's start and
  nowhere else; one that begins with a character is tried only where
  that character's first byte stands, found by `memchr`. With the
  memory these change no bound, only the constant: `/needle/` on ten
  megabytes is 0.03 s with the skip and 0.2 s without.
- **The machine's memory is counted against the cap** (D243): the
  stack, the captures, the matches of a `/g`, and what is remembered,
  while they are held; `out of memory` when the stack cannot grow.
  What is remembered is `marks x (bytes + 1)` bits. It is made when a
  mark is first come to, at once if it is at most 4 KB, and otherwise
  only after 1,024 steps, so a short match over a long string asks for
  nothing; it is not made past 64 MB, nor when the cap has no room for
  it: the machine then goes without, the answer the same, and the
  limit is what stops a match that is long.
- **The limit** (D244, amending D232): 10,000,000 steps and 4 more for
  each word of the program at each byte of the subject. With the
  memory a match cannot reach it: it runs at most one step for each
  word at each byte in each search (measured, with the limit set to
  1,100 and 2 for each: of 2,752 random patterns over subjects up to
  5,000 characters, the only three that faulted have a backreference).
  **What is still more than linear, and faults `pattern match too
  long`**: a pattern with a backreference (`/(y?)x+\1z/` on 12,000
  `x`; `/^(c?)(?:a|aa)*\1c$/` on sixty `a`), and a pattern whose marks
  times the string's bytes are more than 64 MB of bits, or more than
  the cap has room for, when it is one of T568's kind.
- **A knob for the tests**, `CURLY_RE_PLAIN=1`: the machine with none
  of D240 to D242 (nothing remembered, a `RUN` done as a `SPLIT`, an X
  and a `JMP`, every start tried). No program should set it; it is
  there so that the matcher with these can be held to the matcher
  without, which answers by the definition alone.

**After** (`measure.py`, this tree, the default knobs; seconds and
megabytes of the whole program; `--knobs`, the tests' own, is beside
it in `briefs/step19-limit/outputs.txt`):

    pattern, subject                  10 KB        100 KB       1 MB          10 MB
    (the subject alone)               0.00  2.1    0.00  2.0    0.00   2.8    0.05  11.5
    /x+y/ on x...                     0.00  1.9    0.00  2.0    0.05   3.0    0.30  12.3
    /\s+$/ on blanks and an x         0.01  2.0    0.01  2.1    0.04   3.9    0.51  21.8
    /.*b/ on a...                     0.00  1.9    0.01  2.0    0.03   3.0    0.27  12.3
    /^a*$/ on a...                    0.00  2.0    0.00  2.1    0.01   2.9    0.09  11.5
    /needle/ on hay ... needle        0.00  2.0    0.01  2.1    0.01   3.9    0.03  21.0
    /(\w+)/g on words of four         0.00  2.1    0.01  4.2    0.11  24.2    1.04 225.1
    /(\w+)/g on words of 999          0.01  2.0    0.00  2.2    0.01   4.0    0.18  21.9
    /(?:a|b)*c/ on abab...            0.00  2.1    0.01  4.1    0.14  25.8    1.11 242.5
    /(a+)+b/ on a...                  0.01  1.9    0.01  2.0    0.07   3.0    0.83  14.5

Every answer is perl's. Time and memory grow with the string and no
faster. perl is quicker where it looks for a string first (0.01 s for
`/x+y/` on ten megabytes, by the `y`), about the same on the others,
and its two million captured words are 214 MB to these 225. **The one
row to dislike is `/(?:a|b)*c/`**: a loop of a group is still a frame
or two a time round, 24 bytes a character, where perl holds 24 MB for
the lot (it makes a class of `a|b`); it is counted now, and `out of
memory` under the tests' cap of 256 MB at ten megabytes. Under the
tests' knobs (a collection at every allocation, poison, the cap) the
table is the same but for that row and for `/(\w+)/g` on words of four,
which makes two million strings, each with a collection of all the
others: a `/g` with many matches is slow under the stress knob as any
loop that makes many strings is, and the tests keep theirs few.

**How it is held to be answer-preserving** (T570 is the warning: perl's
own shortcut is wrong):

- against perl: `briefs/step19-review/differential.py`, whose subjects
  were at most sixty characters, gives three patterns in ten two more
  subjects of 300 to 5,000 characters (the pattern's own sample
  repeated, and a long run of one character in it); `t/models/rematch.py`
  writes 5104, subjects with long runs, half under `/g`;
- against itself: `briefs/step19-limit/onoff.py` runs every program
  twice, with and without `CURLY_RE_PLAIN`, and compares every line
  both print;
- by breakage: `briefs/step19-mutations.py`, the breakages named
  `limit:`, each a way of answering sooner that answers wrongly.

**The census and `DIFFERENCES.md`**: the census has no probe that met
the limit, and should not move. `DIFFERENCES.md`'s row for the step
limit shrinks to what is left (a backreference), and the count of
environment variables a program reads becomes four.

**Also here, from the review's notes**: two refusals whose messages
misstated perl are reworded (T571): under `/x`, `a+ ?` is `a+?` to
perl and `a+ +` is `a++`, and the message said perl does not compile
them; `m /a/`, a blank after `m`, perl takes, and the message was the
one for a string on the right of `=~`.

#### The step limit, as built

**2026-11-28.** Built as proposed (D240 to D244), in one commit after
the proposal's; this account was written by a fourth session, which
came to the build after the third was cut off before it had checked
it, and was asked to doubt it.

**The argument, read again against the code** (`runtime/regex.c`,
`compiler/src/regex.ts`). What is remembered is one bit for a mark and
a byte; the machine fails on coming to a mark at a byte whose bit is
set. That is sound when whether the rest of the program matches from
there is a function of the place in the program and the byte alone,
and when the earlier visit has finished. The first holds because
nothing after a mark reads how the machine came there: captures are
only written (a pattern with a backreference remembers nothing, T572);
a count is written out, so no counter is state; there is no
lookaround, atomic group, possessive quantifier, conditional or `\G`
in the language; every assertion (`^ $ \A \z \Z \b \B`, under `/m`
or not) looks at the byte alone; and the one rule that looks at the
start of the try, a `/g` match of no length not again where the last
ended (T544), can only bite at the first start of a search, at the
byte it began at, which no later start comes back to. The second holds
because the machine tries depth first and a loop never comes back to
its own mark at the same byte: a quantifier on what can be empty is
refused (D231), so every way round a loop takes a character, a way
made of one time round's `A` and another's `B` included. Between the
matches of a `/g` every byte the last match's way passed is at or
before its end, so what was set past the end was tried and failed;
what was set before it is not come to again; the end itself is
forgotten (T573). A run (D241) sets its mark at every byte it passes,
and a bit there means the run that set it has tried, or is past, every
way out of the run from that byte to the end of the run; a run that
comes to one stops short of it, and a run that begins on one fails.
Where the memory is not made (too large, no room under the cap, or a
backreference) the machine is the old one, and the limit of D244 ends
what is long. Nothing in this was found wrong, and the code was not
changed.

**Held to itself** (`briefs/step19-limit/onoff.py`, every program run
with and without `CURLY_RE_PLAIN`, every line both print compared):
the review's four generators, 100,000 patterns of `wide` and 40,000 of
each of `unicode`, `fold` and `counts`, and 60,000 of `dense`, a mode
written for this account (patterns over `a` and `b` nested three
deep, where the machine comes back to a place by many ways, and a
backreference now and then): **2,676,730 lines the same, none
different**; 53,699 lines after a fault of one of the two runs not
compared. `dense` was seen red twice first, against copies of the
tree broken on purpose (the forgetting between the matches of a `/g`
taken out: 62 lines different in 3,000 patterns; a pattern with a
backreference remembered through: 4), after its first form had shown
nothing for the second, its backreferences being nearly all refused;
the generator was mended until they were taken. With D240 to D242 the
programs that faulted all have a backreference (214); without, 1,287
faulted, most with none (`/a*?b/`, `/.+?A/` on long subjects: a lazy
loop is no run, and the memory is what makes it linear).

**Held to perl** (`briefs/step19-review/differential.py`, 50,000
patterns `wide`, 15,000 `unicode`, 12,000 `fold`, 12,000 `counts`):
**382,146 pairs of a pattern and a subject, 24,794 of them with a
subject of 300 to 5,000 characters, none different**; sixteen patterns
fault, each with a backreference; five batches had their long
subjects taken out and were run again, for perl ran past five minutes
on them.

**The cases of T568, against perl** (`measure.py`; seconds and the most
resident megabytes of the whole program, perl's beside ours, under
the default knobs and under `t/knobs.sh`'s; the whole table in
`outputs.txt`). Every answer is perl's:

    pattern, subject             10 KB           100 KB          1 MB             10 MB
    /x+y/ on x...                perl 0.00 5.3   0.01 5.2        0.00 6.0         0.02 14.4
                                 ours 0.00 2.1   0.01 2.1        0.05 3.0         0.34 12.2
                                 knobs 0.00 1.8  0.01 2.1        0.05 3.0         0.41 12.3
    /\s+$/ on blanks, x          perl 0.01 5.3   0.01 5.5        0.01 6.8         0.03 24.0
                                 ours 0.00 2.1   0.01 2.3        0.04 4.0         0.44 21.8
                                 knobs 0.00 2.1  0.01 2.2        0.04 4.0         0.41 21.9
    /.*b/ on a...                perl 0.00 5.3   0.00 5.2        0.01 6.0         0.02 14.7
                                 ours 0.01 2.2   0.01 2.1        0.03 3.0         0.30 12.3
                                 knobs 0.00 2.1  0.01 2.1        0.04 3.0         0.31 12.3
    /^a*$/ on a...               perl 0.01 5.2   0.00 5.4        0.00 6.1         0.01 14.8
                                 ours 0.01 2.0   0.00 2.1        0.01 2.9         0.06 11.5
                                 knobs 0.00 2.1  0.00 2.0        0.01 2.9         0.08 11.5
    /needle/ on hay ... needle   perl 0.00 5.2   0.00 5.4        0.00 6.8         0.02 24.0
                                 ours 0.00 2.0   0.00 2.3        0.01 3.8         0.01 21.0
                                 knobs 0.00 2.1  0.01 2.1        0.01 3.9         0.01 20.9
    /(\w+)/g on words of four    perl 0.00 5.4   0.01 7.5        0.04 25.9        0.45 213.8
                                 ours 0.00 2.3   0.01 4.2        0.07 24.2        0.49 225.1
                                 knobs 0.02 2.2  0.74 4.2        cut at 120 s     cut at 120 s
    /(\w+)/g on words of 999     perl 0.00 5.4   0.00 5.5        0.01 7.0         0.10 25.2
                                 ours 0.00 2.0   0.00 2.1        0.03 3.8         0.13 22.0
                                 knobs 0.00 2.1  0.01 2.1        0.02 4.0         0.47 22.0

Time and memory grow with the string and no faster, but in two places.
**`/(\w+)/g` on two hundred thousand words under the tests' knobs** is
quadratic, and is the stress knob's and not the matcher's: each of the
strings made is a collection of all the others (a `push` loop of
20,000 strings is 2.4 s under the stress knob and 0.01 s without; this
`/g` of 20,000 matches 0.8 s and 0.007 s). **`/(?:a|b)*c/` on ten
megabytes** is linear in time but holds 24 bytes of stack a character
(242 MB), and is `out of memory` under the tests' cap of 256 MB:
loud, and the one shape to dislike. And T574's `/((?: hay)+)$/`,
which perl is cut at after two minutes on a megabyte, is 0.03 s.

**What still faults `pattern match too long`**: a pattern with a
backreference on a long subject (`/(y?)x+\1z/` on 12,000 `x`, 5509),
and one of T568's kind whose memory would be more than 64 MB or more
than the cap has room for (5511). `out of memory`: a stack that
outgrows the cap (5510). Each is tested at its edge.

**The breakages** (`briefs/step19-mutations.py limit:`), run again
whole on this tree: **36 of 36 caught**, the first run's two holes
having been closed by lines of 5507.

**The census** moved by four probes, all `pvm/` and `son-audit/`
programs with `m /.../` in them: refused before at a later method call
for step 17, they are refused now where the `m` is, by T571's message,
and are open. No WRONG, and none left SAME.

**Doubtful or left**: a lazy quantifier on one character is not a run,
so `/a*?b/` is a frame a character (counted, and linear with the
memory); a loop of a group is a frame or two a time round; the limit's
constant (4 a word at each byte) rests on the argument above and on
the generators, which never met it without a backreference.

#### 19 merged with 17a, 16d, 21 and 22

Merged into main on 2026-11-28, after steps 17a, 16d, 21 and 22 had
landed there. What the merge had to decide: the lexer reads `m`, `s`,
`y` and `tr` after an arrow, after `method` and as an attribute's
argument as names, as 17a reads `q` there (`$o->m`, `$o->s(1)`, `method
y`); a slash after `rand` or `srand` is the operator D207 refuses, and
after a field's `:param`, `:reader` or `:writer` the `//=` of its
default; `$0` is no match variable (21a's refusal of it holds); `=~`
and `!~` keep step 19's row of perlop's table beside 22's `~`, and
17a's refusal of `=~` after `isa NAME` holds; a match of an object, a
reference of any kind or a handle is D112's fault, of undef D48's; a
match on a field, in `ADJUST`, in a field's default and in a method is
a match like any other, and `/g` has no state to keep (D233); the case
escapes and `\Q` stay refused in a pattern (D229) and are in in a
string. **T721, a WRONG of the merge alone** (D291): a match under `/g`
given back to a call for nothing, which perl matches once there,
moving `pos`; D245's fault holds for it (6905). Programs:
`docs/briefs/merge-19/`.

### 21. Files and the outside

Referee: perl. Size: large.

`open`, `close`, `readline`, `eof`, `print` to a handle, stdin,
`@ARGV`, `%ENV`, `exit`, file tests. Decides: handles as values;
`print $fh LIST` or only `print {$fh} LIST` (D21); what an error from
the system is (`$!`'s text comes from the C library and differs
between machines, so a `same` test can't print it).

**Proposed 2026-11-27, by Fable 5.2, under Stevan's standing
instruction of 2026-11-27 ("I pre-approve all your recommendations"):
each question is answered by its recommendation, D210 to D221, his to
overturn.** Its statements about perl are `briefs/claims21.py`, which
`claims.py` reads (85 programs, each run under perl 5.42.0 as it was
written; a row there may give perl its stdin, arguments and
environment, as a golden test's headers do). The size matches the
workbench's model for a step that adds a kind of value and a harness
change: large, so it is split (D210), and 21a is proposed in full,
21b and 21c in outline, each to be proposed again in full when it is
built.

**The census**: 31 refused probes stop at `%ENV`, 19 at `@ARGV`, 3 at
`exit`, 2 at `STDOUT`, 22 at `open` (21b).

#### The picture

**The outside is four things a program reads and one it does**: its
arguments, its environment, its stdin, the files (21b and 21c), and
the status it exits with. The first two are a perl array and a perl
hash filled before the program starts, so they are 9's and 12's
containers with a name the program does not declare. Stdin is read by
one new expression, `<STDIN>`, which is a line where one value is
wanted and every line that is left where a list is: the same split as
an array's count and its elements, so it goes wherever an array goes
in the compiler's notion of a list (`listy`, `shaped`, `addItem`).
`exit` is a statement. What a program reads from outside is bytes;
perl makes each byte a character unless `use open` says UTF-8, and so
does the language.

**The harness** has given a test its stdin, arguments and environment
since step 0 (`# stdin:`, `# args:`, `# env:`), but not the same
environment to perl and to the compiled program: perl got `PATH` and
the seed, the program everything. 21a gives both the same (D220), and
21b adds a clean directory for each run, with files a test names.

#### The language at 21a

- **`@ARGV`**: the program's arguments, an array the program may
  change (`shift @ARGV`), each a string of the argument's bytes, one
  character each (T503). Everything an array takes. `my @ARGV` is
  refused (perl takes it in silence and hides the arguments, T505).
- **`%ENV`**: the environment, a hash, each name and value a string
  of bytes, one character each. **Read-only**: a store, a `delete`, an
  assignment to it, through a reference too, is the fault `%ENV is
  read-only` (perl makes a string of what is stored, T504, and a child
  process would see it; the language has no child processes). Its
  keys are in the order the environment had them (D27). `my %ENV` is
  refused.
- **`<STDIN>`**: where one value is wanted, the next line with its
  newline, or the last line without one, or undef at the end of the
  input, every time after; where a list is wanted (a call's arguments,
  `say`, the right of a list assignment, a loop's list, `(<STDIN>) x
  N`, `return`), every line that is left (T508). Without `use open
  ':std', ':encoding(UTF-8)'` each byte is a character (`é` is two,
  T502); with it the input is UTF-8, and a malformed sequence, a
  surrogate, a character past U+10FFFF, an overlong form, a
  noncharacter, or a character cut short by the end of the input is a
  fault, `malformed UTF-8 read` (perl warns of all but the last, and
  drops that one in silence, T502).
- **A loop's test** (T501): `while (my $line = <STDIN>) { ... }` and
  `while (TARGET = <STDIN>) { ... }`, brackets or a unary plus
  between or not, are tested with `defined`, as perl tests them, so a
  last line `0` is read. A readline, or `=` of one, as the whole test
  of `until`, of a C-style `for`, or under the `while` or `until`
  modifier, is refused, and `while (<STDIN>)` (perl's global `$_`,
  T511) too: write the `while` above. Anywhere else a line is tested
  for truth as any string is (`if (my $l = <STDIN>)` is false for
  `0`, as in perl).
- **An element assigned a line** (T508-order): perl works the element
  out before it reads, against D80's order for a value with a call in
  it; so `ELEMENT = <STDIN>` is refused when the element's index, key
  or head reads stdin or calls a sub, and is otherwise the same in
  either order.
- **`eof(STDIN)`**: true at the end of the input, brackets always.
  `eof()` (the files of `@ARGV`, T509) and `eof` alone (the handle
  last read) are refused.
- **`exit;`, `exit EXPR;`, `exit(EXPR);`**, with an `if` or `unless`:
  a statement. Its argument is a named unary operator's (`exit 1 + 1`
  is 2; an operator after it that binds more loosely is refused, as
  perl warns, T506); a whole number as D40 and the `whole number
  wanted` rule make one; the status is its low eight bits (`exit 256`
  is 0, `exit -1` 255). stdout and stderr are flushed; a `try` does not
  catch it (T507), and it leaves from anywhere.
- **`say STDOUT LIST;`, `print STDOUT LIST;`, `printf STDOUT FORMAT,
  LIST;`, `printf STDERR FORMAT, LIST;`**: STDOUT is the second handle
  beside 15b's STDERR, and `printf` to either formats (T500: the
  compiler took `printf STDERR` and printed the format as text and
  the values after it, a WRONG of the merge of 15b and 16b).
- **`chomp(my $x = EXPR);` and `chomp($x = EXPR);`**: the assignment,
  then `chomp($x)`, a statement as 16c's `chomp` is (T512).

**Refused in 21a**, each with a message: `readline`, `<>`, `<<>>`,
`<FH>`, `<$fh>` (21b), `<*.c>` (a glob, T513); `STDIN` anywhere but in
`<STDIN>` and `eof(STDIN)`; `$0` (T510: perl's is the path it was
given); the loop shapes above; `my @ARGV`, `my %ENV`.

#### What perl does that the obvious build gets wrong

T500 to T515, each a row of `claims21.py`: the printf to a handle the
compiler already took (T500); `defined` added to exactly some loop
tests and not to others (T501); bytes as characters, and perl's
silent loss of a cut character (T502, T503); stores to `%ENV` made
strings (T504); `my @ARGV` taken in silence (T505); exit's status
(T506) and a `try` that does not catch it (T507); a readline in list
context reads all (T508), and **an element assigned a readline is
worked out before the line is read** (T508-order, found writing this:
`$h{<STDIN>} = <STDIN>` takes the first line for its key, where
`$h{k()} = v()` calls `v` first); `eof()` and `eof` are not
`eof(STDIN)` (T509); `$0` (T510); `while (<STDIN>)` and `$_` (T511);
the oracle's perl sees `PERL_HASH_SEED` (T514).

#### The decisions, each the recommendation

- **D210: three sub-steps**: 21a stdin, `@ARGV`, `%ENV`, `exit`,
  STDOUT and `printf` to a handle, and the harness's one environment;
  21b `open` with three arguments and a lexical handle, `close`,
  `<$fh>`, `eof($fh)`, `print {$fh}`, handles as values, `$!`, and a
  clean directory per run; 21c file tests, `unlink`, `rename`,
  `mkdir`, `rmdir`, `opendir` and its kin. Each is proposed in full,
  reviewed, built, green and committed before the next. Rejected: one
  step (the review could not hold it all).
- **D211: `<STDIN>` is the one readline of 21a**, a line or undef
  where one value is wanted and every line where a list is, wherever
  an array is the one or the other; bytes as characters, UTF-8 under
  `use open`, every malformation a fault. Rejected: `readline(STDIN)`
  as a second spelling (21b decides `readline`); decoding UTF-8
  without `use open` (WRONG: perl counts bytes); perl's silent drop of
  a cut character (a fault is safe).
- **D212: `while (... = <STDIN>)` is tested with `defined`, and the
  other loop shapes perl rewrites are refused.** Rejected: following
  perl into the C-style `for` and the modifiers too (each one more
  shape to get right, and the `while` says them all); refusing `if
  (my $l = <STDIN>)` (perl's answer is the string's truth, which the
  language gives).
- **D213: an element assigned a readline is refused when working its
  place out could read stdin or call a sub.** Rejected: generating
  that one assignment in perl's order (a second order for one shape);
  refusing every element on the left of a readline (`$lines[$i] =
  <STDIN>` is common and safe).
- **D214: `eof(STDIN)`, brackets always; `eof()` and `eof` refused.**
- **D215: `@ARGV` is an ordinary array, filled as the program starts;
  `my @ARGV` refused.**
- **D216: `%ENV` is a hash filled as the program starts, and
  read-only: a change is the fault `%ENV is read-only`; `my %ENV`
  refused.** Rejected: a writable `%ENV` that makes strings of what is
  stored (machinery for nothing a program here can see); refusing
  `%ENV` whole.
- **D217: `exit` is a statement whose argument is a named unary
  operator's, its status the low eight bits of a whole number; it
  flushes, and no `try` catches it.** Rejected: a fault outside 0 to
  255 (perl's answer is fixed and easy to give).
- **D218: STDOUT is a handle beside STDERR, after `say`, `print` and
  `printf`; `printf` to either formats.** Rejected: refusing `printf
  STDERR` (16b's note had it Later; it is one line now, and the
  compiler took it already, wrongly).
- **D219: `chomp(my $x = EXPR);` and `chomp($x = EXPR);`.** The
  idiom that goes with reading a line.
- **D220: one environment for perl and the program in every check**:
  `PATH`, the collector's knobs, and the test's `# env:`, nothing
  else of the machine's (perl has the seed beside them, T514); the
  oracle marks an `exit` in a `dies` test (`Warned.pm` overrides
  `exit`), closing "The checks themselves"'s item for step 21; a claim
  may give perl stdin, arguments and an environment. Rejected: leaving
  the program the machine's environment (a test that reads `HOME`
  would pass here and fail elsewhere).
- **D221: `finally` and `defer` stay refused** (D144 stands): 21a
  has nothing to clean up, and 21b's handles are closed when they are
  collected or the program ends; `try`/`catch` and `close` say it.
  Rejected: taking them for 21b (perl 5.42 warns of `finally`, and
  `defer` needs `use feature`, which D16 cuts).

#### Tests

A model, `t/models/io.py`, writes `same` tests with stdin, arguments
and an environment in their headers (lines in each context, `@ARGV`
changed, `%ENV` read, `eof`, `exit` at its edges, STDOUT, `printf` to
both handles as a `warns` test), and each fault's edge (malformed
UTF-8 of each kind, `%ENV` changed each way, `exit` of undef and of a
non-number, undef where a string is wanted from a line read past the
end). Refusals from a table by hand (`briefs/step21-refusals.py`).
The harness's own: a `t/checks/` fixture for a `dies` test that
exits 255, and one for a test that reads a variable it did not set.
Numbers 4700 to 5099.

#### How it moves the other files

`SURFACE.md`: `@ARGV`, `%ENV`, `exit`, stdin, `printf` to a handle to
In; `$0` Cut; `open` and the rest stay Later for 21b and 21c.
`DIFFERENCES.md` gains: `%ENV` read-only (a guess: accident, rarely);
`while (<STDIN>)` refused (habit, often); `eof()` refused (habit,
rarely); a cut character a fault. The census: its step-21 rows for
`exit` and `STDOUT` go, and `%ENV` and `@ARGV` stop being "not
declared".

#### 21b and 21c, in outline

21b: `open(my $fh, '<', $path)` and `'>'`, `'>>'`, three arguments
always; a handle is a new kind of value, true, `==` by identity, D112's
fault where a number or a string is wanted; `print {$fh} LIST` (and
`print $fh LIST`, which T111 refuses today, to be decided with D21);
`<$fh>`, `eof($fh)`, `close($fh)`; an `open` that fails returns false
and sets `$!`, whose text is the C library's, so `$!` is a string no
`same` test prints; `open ... or die` is D146's refusal, so `die ...
unless open(...)`; each run of a test in a directory of its own, with
files a header names. 21c: `-e -f -d -s -r -w -x -z`, `unlink`,
`rename`, `mkdir`, `rmdir`, `opendir`, `readdir` (sorted by the test,
since the order is the system's), `closedir`.

#### What the review found

No second agent could be started in the session that built 21a (the
tools it had did not include one), so the review was the builder's
own, done as a pass apart from the proposal and held to perl:
`briefs/step21-review/contexts.py` puts a readline in 74 places
(every context the compiler distinguishes: assignments of one value
and of a list, brackets, call arguments, `return` and a sub's last
statement, `map`, `grep` and `sort` blocks, a loop's list and test,
`x` both ways, slices, the logical operators, an element on the left,
`eof`), each with and without `use open`, under seven inputs (empty,
a last line `0`, an empty line, blanks), and runs each under perl and
the compiler. Its first run, before anything was mended
(`first-run.txt`): 860 the same, 90 faults, 70 refusals, and **two
WRONGs, one program under both `use open`s: T516**. Once a line has
been read, perl's message for a `die` or a `warn` that does not end
in a newline names the handle and how many lines it has given, `oops
at FILE line 7, <STDIN> line 2.`; not after `eof(STDIN)` alone, nor
after a read that found nothing. Mended by agreeing: the runtime
counts the lines read, and `unwind.c`'s message says so (4717, 4718,
and four claims, T516 to T516-newline). Rerun after the build: see
"21a, as built".

**And then a second reader** (2026-11-28, Fable 5.2 in a session of its
own, which did not write 21a; `briefs/step21-review/README.md` has the
account, `reader/` its driver and ten files of cases): 3,829 runs of
about 2,400 programs beside perl, stdout, stderr and the exit status
each compared. **Six ways to be WRONG, T517 to T522**, all mended:
perl warns of `exit - 1` as of `length - 5` (refused, T94's rule);
perl warns `Value of <HANDLE> construct can be "0"` of a line assigned
on the left of `&&` or `||`, which an `if` with no `else` is, the
`if (my $l = <STDIN>) { ... }` this section had given as its example
(refused there, in where perl is silent); perl folds a constant test
away and then reads the element first, or tests a loop's line with
`defined` (a line read beside a constant test is refused); **a sub
called for nothing that gives `<STDIN>` back reads one line, not all**
(agreed: `codegen.ts` builds a given list so); and `chomp(my $x =
EXPR)` at the end of a sub or a block was worth the string, where
perl's is a count (no value now, as `chomp($x)` is none). **D222** is
the two refusals, and **D223** a `PATH` that is the same on every
machine for perl and the program; both the reviewer's defaults, his to
overturn. Tests 4851 to 4874 (refusals, `step21-refusals.py --review`),
4880 and 4881 (faults), 4890 to 4892 (`same`), a fixture
`same-env-path`, and 42 claims. After the mending: 2,572 the same, 621
faults, 634 refusals, no WRONG. What it did not do is at the end of
its README: the builder's `contexts.py` was not rerun, and the
breakages' script not extended.

#### 21a, as built

**Built 2026-11-27, by Fable 5.2, under Stevan's standing
instruction.** Everything proposed above, and T516 from the review.

**In the compiler.** The lexer has a token for `<STDIN>` where a value
may begin (`readline`), and refuses every other `<...>` there by what
it holds; `<<>>` too. The tree gains `readline` and `stdineof`, and a
statement `exit`; a `call` has `handle`, the handle's name, where it
had `stderr`. `names.ts` gains `STDIN` (`stdin`), `eof`, `exit`, and
STDOUT as a `handle` beside STDERR, each with its `printf`. The parser
reads `exit` as a named unary operator's argument, `eof(STDIN)`, and
`chomp(my $x = EXPR)` as the assignment of what `chomp` makes of the
value, one statement, so that the `my` is the enclosing block's. The
resolver makes `@ARGV` and `%ENV` file variables the first time either
is named (`builtins`), and refuses a `my` of either. `shapes.ts` has
`readsLine`, the loop test perl tests with `defined`; `shaped` and the
code generator's `listy` count a readline as an array is counted; the
checker refuses the loop shapes, D213's element, and counts a readline
as no constant for D53. The code generator: `rt_readline` where one
value is wanted, `rt_list_add_lines` where a list is, `rt_is_undef` for
the `while`'s test, `rt_argv` and `rt_environ` as the program starts,
`main(argc, argv)` and `rt_run_args`.

**In the runtime** (`runtime/io.c`, included by rt.c): a line is read
with `getc` into a buffer kept in the context (so a fault leaves none
to free); a byte past ASCII is made two bytes of UTF-8, or under `use
open` the line is checked as perl's `:encoding(UTF-8)` checks it;
`eof(STDIN)` looks at a character and puts it back; `%ENV` is filled
with the name kept in a frame of its own while the value is made, then
marked `RT_FROZEN_READONLY`, a bit `hash.c`'s one gate for changes
looks at; `rt_exit` flushes and exits; `rt_printf_err` is `sprintf`
written as `print STDERR` writes. The context counts the lines read,
for T516.

**The harness** (D220): `t/run.sh` runs a test's program under `env
-i` with `PATH`, the knobs and the test's `# env:` (and what the
sanitizers are told); `t/checks.py` gives perl and the program the
same (`program_environment`), perl its seed beside; `Warned.pm` marks
`exit`. Three fixtures: `same-env-machine`, `same-env-knob`,
`dies-exits`, each seen to go red with its mend taken out.
`claims.py` gives a row its `stdin`, `args` and `env`.

**The builder's defaults**, each Stevan's to overturn: `printf(STDOUT
...)`, a handle in the brackets, is refused (perl takes it); `chop(my
$x = ...)` stays refused, D219 being `chomp`'s; the D213 rule counts
`eof(STDIN)` as a read; `print STDIN` is refused with a message of its
own; a `# args:` or `# env:` header cannot hold a byte past ASCII (a
header comes before `use utf8;`, T73), so the bytes of `@ARGV` and
`%ENV` past ASCII are held to perl by claims (T503) and by the line
read without `use open`, which goes through the same function.

**Tests.** 4700 to 4716, 4719 and 4720 to 4733 from `t/models/io.py` (lines
in every context, bytes, UTF-8, `eof`, `@ARGV`, `%ENV`, STDOUT,
`printf STDERR` as a `warns` test, `chomp` of an assignment, numbers
read, a line tested, a sub that gives the lines back, and `exit` at
each of its edges; 4719 and 4763 to 4766 close the breakages' holes);
4717 (`dies`)
and 4718 (`warns`) by hand, written by `make oracle`, for T516; the
faults 4740 to 4762 from the model (each kind of malformed UTF-8, the
cut character alone and after text, in a line and in a list; `%ENV`
changed seven ways; `exit` of a string, undef and a reference; a line
past the end printed and chomped; a byte past ASCII printed without
`use open`); 4800 to 4850 refusals from a table by hand
(`briefs/step21-refusals.py`). 2788, 2846 and 3144, refusals of steps
15 and 16 that named step 21, are `same` tests now.

**The review, rerun after the build** (`second-run.txt`): 862 the
same, 90 faults, 70 refusals, no WRONG.

**Broken on purpose** (`briefs/step21-mutations.py`, 55 breakages of
the runtime and every pass): 51 of 55 caught the first time.
Three holes, closed: an overlong form of three bytes (4763), `printf
STDERR` not looking at what it prints for a character past ASCII
(4765), and a sub that gives `<STDIN>` back counted as one value
(4719, 4766). One breakage nothing can see: a sequence begun by F5 to
F7 is past U+10FFFF, which the check of the character refuses too
(4764 holds the fault all the same). Run again whole, after the holes
were closed (in two pieces, `--to 28` and `--from 28`, under the
machine's time limit): 54 of 55 caught, the 55th that one.

**The census** (`make census`, sorted): 49 probes are SAME that were refused (45 at `%ENV`, `@ARGV` or `exit`, four of step 21's rows), 4 LOUD (three change `%ENV`, D216), 11 that stopped at `open` stop at `<$fh>` now, still 21b's, and 3 are refused by design (D211: `<DATA>` and a glob) and moved; **1,349 SAME, 182 LOUD, 1,195 REFUSED (435 for a later step, 760 open), 4 UNJUDGED, of 2,730 run, 2,850 by design, no WRONG**, no probe left SAME.

**Doubtful or left.** No second reader looked at the proposal: the
review is the builder's, which is weaker than step 14's, and the next
to take step 21 should have 21a read again by one. Each default above.
`%ENV` is read-only where perl lets a program change it; `while
(<STDIN>)`, the commonest way to read lines in Perl, is refused for
`$_`. **21b and 21c are not built**: files, handles as values (the
choice between `print {$fh}` and `print $fh`, D21 and T111), `$!` and
the clean directory per run; file tests and directories. The next to
take step 21 starts with 21b's proposal. Not yet run on Stevan's Mac.

#### 21b, the proposal

**Proposed 2026-11-28, by Fable 5.2, under Stevan's standing
instruction of 2026-11-27: each question is answered by its
recommendation, D270 to D283, his to overturn.** Its statements about
perl are the `STEP21B` rows of `briefs/claims21.py` (66 programs; a row
may name files, which stand in the directory perl runs in), and
`briefs/step21b-review/errno.py`. Size: large, as the outline said; cut
to text files through lexical handles, with what is left listed as 21c.

**The picture.** A file is read and written through a *handle*, which
is a value: to perl a reference to a glob, and here a reference of a
fifth kind, so that everything D112 says of a reference is said of it
(true, defined, `==` by identity, a fault where a number or a string is
wanted, `ref` gives `GLOB`). `open` puts one in a scalar variable; a
line is read with `<$fh>`, which is `<STDIN>` with another handle and
keeps every rule 21a and its review gave that (D211 to D213, D222);
`print`, `say` and `printf` write to one. The hard part is not the
files: it is three pieces of state perl keeps beside them, each of
which shows in what a program prints or exits with, and each of which
has a past.

1. **errno.** An uncaught `die` exits with errno when it is not 0
   (T319), and an `open` that *works* leaves it at 25, ENOTTY: perl
   asks whether the new file is a terminal (T680). So `open(...); die
   "x\n";` exits 25. A readline that meets the end of its input sets it
   back to 0 (T681), `eof()` does not, and the end once met is not
   looked for again. So the language keeps perl's errno (D272), which
   it had refused to (D151), and stdin's reads are part of it.
2. **The handle read last.** A `die` or `warn` whose message does not
   end in a newline names the handle read last and its line, `<$fh>
   line 3`, *while that handle lives and is not closed* (T682, T516 was
   stdin's). Whether a handle lives is perl's count of references,
   which a collector cannot know. So: exact for stdin, nothing for a
   handle that was closed, and a fault for one that is still open
   (D279).
3. **What is written and not yet in the file.** perl holds 8192 bytes
   back, and frees a handle, writing what it held, the moment its last
   reference goes (T692). A collector closes it later. So no file is
   open twice when one of the two writes: the second `open` is a fault,
   after a collection (D276); and then nothing a program reads can tell
   when a write reached its file.

**The language at 21b.**

- **`open(TARGET, MODE, PATH)`**, brackets always, three arguments
  always. TARGET is `my $fh` (where a `my` may stand: the statement's
  own, or in the test of an `if`, an `unless` or a `while`) or a scalar
  variable. MODE is one of the string literals `'<'`, `'>'`, `'>>'`
  (either quotes). PATH is one value, a string. Its value is `1`, or
  undef when the system refuses, as perl's is. The variable is given a
  handle either way (T686): a new one when it holds undef, the one it
  holds, opened again, when it holds a handle (T685: every copy sees
  the new file); anything else in it is a fault, `not a file handle`
  (perl dies).
- **`open(...) or die LIST;`, `open(...) || die LIST;`** and the same
  after `close(...)`: statements (D274). `die ... unless open(...)`,
  `if (open(...)) { } else { }` and `open(...)` alone are what they
  were already.
- **`close($fh)`**, and `close $fh;` as a statement: what was written
  reaches the file, and the value is `1`. Closing a handle that is not
  open is a fault (perl gives false, in silence: D277).
- **`<$fh>`**: a scalar variable in the angle brackets, and everything
  `<STDIN>` is: a line or undef where one value is wanted, every line
  left where a list is, `while (my $l = <$fh>)` tested with `defined`,
  the same refusals (D281). **`eof($fh)`**, brackets always, one value
  in them.
- **`print $fh LIST;`, `say $fh LIST;`, `printf $fh FORMAT, LIST;`**: a
  scalar variable first after the word, a blank, and what begins a
  value, by perl's own guess narrowed (D278); and **`print { EXPR }
  LIST;`**, one expression in the braces. The handle is worked out
  before the list (T683). The list is not in brackets of its own, as
  after `STDERR`.
- **`$!`**: a string, the system's words for why the last `open`
  failed. It may be read only while the last `open` is one that failed
  (D273); anywhere else it is the fault `$! where no open has just
  failed`. In double quotes too.
- **Bytes and characters** as stdin and stdout have them (D280):
  without `use open ':std', ':encoding(UTF-8)'` a line read is bytes,
  one character each, and a character past ASCII written is a fault
  (D39); with it a file is UTF-8 both ways, a malformed or cut sequence
  read is `malformed UTF-8 read`, a noncharacter written a fault.
- **Only plain files** (D275): a directory, a device or a pipe that
  `open` reaches is the fault `open of what is not a plain file`; a
  NUL or a character past ASCII in a name is a fault.

**Faults** (D277): `not a file handle`; `read of a file handle that is
not open`, `read of a file handle opened for writing`; `write to a file
handle that is not open`, `write to a file handle opened for reading`;
`close of a file handle that is not open`; `eof of a file handle that
is not open`, `... opened for writing`; `open of a file the program has
open, one of the two for writing`; `open of what is not a plain file`;
`a NUL in a file's name`, `a character past ASCII in a file's name`;
`$! where no open has just failed`; `a die or a warn with no newline
at its end while a file a line was read from is open`; `write to a
file failed`.

**Refused**, each with a message: `open` with two arguments, without
brackets, with a mode that is not one of the three literals (`'+<'`,
`'<:raw'`, `'< '`, a variable, a pipe), with a first argument that is
not `my $x` or `$x`; a bareword handle (perl 5.42 refuses it too);
`<$h{fh}>` and anything in angle brackets but `STDIN` or one scalar
variable (a glob to perl, T693-element); `print $fh` before `(`, `\`
(perl warns), or with no blank; `print {$fh};` with nothing to print;
`print($fh ...)`; `close` of more than one value; `eof $fh` without
brackets; `$!` assigned to, `${!}`, `%!`, `$!` in a string before `[`,
`{` or an arrow and one of them (T689); `binmode`, `seek`, `tell`,
`readline`, `fileno`, `opendir` and the rest of perl's words for files,
as words not in the language; `local $/`, `$.`, `$,`, `$\`.

**Left for 21c**: file tests (`-e -f -d -s`), `unlink`, `rename`,
`mkdir`, `rmdir`, `opendir` and its kin. 21c must see D276: a file
test or an `unlink` of a file the program has open for writing would
see what perl has already written and the language has not.

#### What perl does that the obvious build gets wrong (21b)

T680 to T693, each a row or several of `claims21.py`: errno after an
open that worked, and what an uncaught `die` then exits with (T680);
a read that meets the end zeroes it, `eof()` does not (T681); the
handle read last in a message, while it lives (T682); the handle worked
out before the list (T683); after a handle, brackets are no argument
list, and the guess of what is a handle (T684); `open` of a variable
that holds a handle opens the same one again (T685); a failed `open`
leaves a handle (T686); what perl says, and does not say, of a handle
that is closed (T687); `open` of undef, of a name with a NUL, of a
directory (T688); `$!` in a string (T689); the forms of `open` perl
takes in silence (T690); bytes and characters (T691); what is written
is held back (T692); a line assigned and tested (T693).

#### The questions, each with its recommendation (21b)

- **Q1. What is a handle?** (a) a reference of a new kind, with every
  rule of D112; (b) a kind apart, with faults of its own. **(a)**
  (D271): perl's is a reference, `ref` says `GLOB`, and every place a
  value can stand already says what a reference does there.
- **Q2. errno**: (a) keep perl's, by the three things that change it;
  (b) fault every uncaught `die` once a file was opened (D151's way).
  **(a)** (D272): (b) takes away the message of `open(...) or die
  "...: $!"`, which is the reason to write it. The cost is a claim
  about the whole language, that nothing else moves errno, held by
  `errno.py` over every golden test perl runs.
- **Q3. Where may `$!` be read?** (a) anywhere, as a string, while the
  last `open` failed, a fault otherwise; (b) only in the `die` of
  `open(...) or die`; (c) anywhere, perl's text whatever it is. **(a)**
  (D273): (c) prints `Inappropriate ioctl for device` after an open
  that worked, which is perl's past showing; (b) refuses `unless
  (open(...)) { warn "...: $!"; return }`.
- **Q4. `open(...) or die`**: (a) in, as a statement, with `||` too
  and after `close`; (b) refused as D56 and D146 refuse `$x or die`.
  **(a)** (D274): it is how Perl opens a file.
- **Q5. `print $fh LIST` or only `print {$fh} LIST`?** (a) both; (b)
  the braces only (D21's wariness). **(a)** (D278): the plain form is
  what is written, and the lexer already knew perl's guess, to refuse
  it (T111).
- **Q6. A file open twice**: (a) a fault when one of the two writes;
  (b) perl's buffer of 8192 bytes and its moment of freeing, copied.
  **(a)** (D276): (b) cannot be had without counting references.
- **Q7. The handle read last, in a message**: (a) exact for stdin and
  for a closed handle, a fault for an open one; (b) always name an open
  one (WRONG when perl has freed it); (c) refuse `die` without a
  newline in any program that reads a file. **(a)** (D279).
- **Q8. What perl answers in silence for a handle not open** (`close`
  false, `eof` true): (a) faults; (b) perl's answers, and errno 9.
  **(a)** (D277): each is a mistake in the program.
- **Q9. List context for `<$fh>`**: in, since 21a built it for stdin
  and the review held it (D281).
- **Q10. The harness**: each run of perl and of the program in a
  directory of its own, with the files the test's `# file:` headers
  name and nothing else (D282).

#### Tests (21b)

A model, `t/models/file.py`, in which a file is a Python `bytes` and a
handle a record, writes `same` tests (reading in every context, writing
and reading back, appending, handles as values, `open or die` both
ways, errno through a `die`'s exit status, the message's handle) and
each fault's edge; refusals from a table by hand
(`briefs/step21b-refusals.py`); a unit test in C for the collector
closing a dropped handle and a failed write. Numbers 6400 to 6699.

#### How it moves the other files (21b)

`SURFACE.md`: `open`, `close`, `<$fh>`, `eof($fh)`, `print $fh`, `$!`
to In; two-argument `open`, bareword handles, `binmode`, `seek` Cut or
Later. `DIFFERENCES.md` gains: a `die` with no newline while a file is
being read (a guess: habit, often); a file open twice; `$!` only after
a failed open; `close` twice a fault; only plain files. The census: the
rows for `open` and `<$fh>` go.

#### What the review found (21b)

No second agent could be started in the session that built 21b, as
none could in 21a's; so the review is the builder's, in two passes held
to perl, and 21a's lesson stands (its builder's pass found one WRONG,
and the reader who came after found six): **21b wants a second reader
too**. `briefs/step21b-review/README.md` has the account.

**The claim under D272**, that nothing else in the language moves
perl's errno, is `errno.py`: every golden test that perl runs to its
end, run again with `$! = 77;` after its pragmas. 258 of 295 end with
77; the 17 that end with 0 each read stdin to its end, the 4 with 34
each underflow (D151), and 16 end by `exit`.

**The hunt**, `hunt.py`: 3,453 programs in seven families (21a's 74
places for a readline, with `<$fh>`; a handle wherever a value stands;
what follows `print $x `; `$!` and a `die`'s status after each thing
that moves errno; files of bytes; sequences drawn by chance; and, written
after T696 was found, a variable first after each list operator), each run
by perl and by the compiler in directories of their own, stdout, stderr
and the exit status compared. Of 21b's own it found nothing, before
the mending below or after it.

**Three WRONGs were found by reading**, two of them 21b's own, asking of
each argument what a value of the language loses that perl's has, and
each was then shown with perl:

- **T694**: what follows `open`'s mode is a list, to perl. `open($fh,
  '<', @names)` opens the file the array's one element names; the
  compiler took the array for its count and tried a file called `1`.
  A name that is a list by how it is written is refused (D285).
- **T695**: `$!` is perl's own variable, read when the operator it is
  an operand of runs, so `say $!, f();` and `$! . f()` say what `f`
  left there. The compiler made the string where `$!` stood. `$!` now
  stands in a string, or alone on the right of `=` to a scalar
  variable, and nowhere else (D284).

- **T696**, in steps before this one: perl's guess that a variable
  first after a list operator is a file handle (T111, T125) is made
  after every list operator, and `warn $x -1;`, `die $x -1;`, `join $x
  -1, ...` and `reverse($x -1, 2)` do not compile. The compiler had
  taken each since steps 10a and 15 and run it as a subtraction. Found
  reading perl's lexer for what it takes for a handle; refused now, by
  T111's rule (D286).

All three are the reviewer's defaults, Stevan's to overturn. Tests 6592
to 6608 (refusals), and the claims T694 to T696.

#### 21b, as built

**Built 2026-11-28, by Fable 5.2, under Stevan's standing instruction.**
Everything proposed above, with the review's amendments. Nothing of
the proposal was cut.

**In the compiler.** The lexer: `<$name>` is a `readline` token with
the variable's name; `$!` is a word of its own, and in a string a piece
(`errno`), refused before a subscript; a scalar variable right after
`say`, `print` or `printf` is marked `handle` when a blank and then what
begins a value follow it, by perl's own guess narrowed (the lexer then
expects a value after it), and a brace right after one of those words
is a `handle` brace, whose closing ends no value. `names.ts` gains
`open` (a kind of its own, which the parser reads), `close`, `$!`, and
six names no program can write: `open <`, `open >`, `open >>`, `open
handle`, `eof handle`, `print handle`. **`open(TARGET, MODE, PATH)` is
built as nodes the tree already had**: the builtin named for its mode,
applied to the path and then to the target assigned its handle (`$fh =
open handle($fh)`, a new one for a `my`), so that the resolver, the
walks and the code generator read it as they read any builtin and any
assignment, and the path is worked out first. `print` to a handle is a
`call` with `to`, whose first argument is `print handle` of the handle:
the handle is the list's first item, worked out first, and kept there.
`<$fh>` is the `readline` node with a `handle`; `eof($fh)` and
`close($fh)` are builtins; `open(...) or die LIST;` is a `do` of a
`binary`. The checker: a file statement is done for what it does, its
`my` the statement's own; `$!` only where D284 has it (`errnoRead`);
`open`'s path one value (D285); what opens, closes or asks of a file is
a read for D213. The resolver reads a readline's variable. The code
generator gained four lines.

**In the runtime** (`runtime/file.c`, which rt.c includes): a handle is
`RT_TAG_GLOB`, a reference, its payload an array's block that holds
nothing; what it is for is an `rt_file` on the context's list (the
`FILE *`, the mode, the lines given, the file's device and number). A
collection closes the file of every handle it did not reach, between
its mark and its sweep; the program's end closes the rest. `open` asks
whether the file is open already (D276), collecting first; opens with
`open(2)`; faults for what is no plain file; sets perl's errno to the
system's on failure and to what `isatty` leaves on success. `io.c`'s
reading takes a `FILE *`, and its end, once met, is not looked for
again; a read that meets it zeroes perl's errno, `eof` does not.
`unwind.c`: an uncaught `die` exits with perl's errno when it is not 0;
a message with no newline faults when the handle read last is a file's
that has given a line (D279). `format.c`'s format may be an item of its
list other than the first.

**The harness** (D282): `t/run.sh` runs each test's program in
`build/t/NAME.dir`, made empty, with the files its `# file:` headers
name; `t/checks.py` runs perl and the program in a directory of the
run's own with the same files and the test's source at its path
(`run_dir`), and the census does too. Four fixtures of the oracle
(`same-file-header`, `same-file-not-the-repository`, which the check
would pass if perl ran in the repository's root, `same-file-header-name`,
`same-file-header-twice`). Every run has at most 256 files open at once
(the cloud machine allows 20,000, and no test met the limit). The census's judge takes an uncaught `die`
that exits with perl's own status for what it is.

**The builder's defaults**, each Stevan's to overturn:

- A `die` or `warn` with no newline while a file is being read is a
  fault (D279). The alternative that agrees with perl more often, always
  naming the handle, is WRONG whenever perl has freed it.
- `$!` only in a string or alone on the right of `=` (D284), and only
  while the last `open` failed (D273).
- No file open twice when one of the two writes (D276); only plain
  files (D275): `/dev/null` is refused.
- `close` of a handle that is not open, and `eof` of one, are faults
  where perl is silent (D277).
- `print $fh (...)` and `print $fh -1` are refused where perl prints to
  the handle (D278); `print($fh ...)` too.
- `open(...) or die` is the only statement joined to another; `or
  return`, `or next`, `or warn` are refused (D274).
- `open`'s first argument is `my $fh` or a scalar variable: not an
  element, not a field (D271).
- `<$fh>` takes a scalar variable only; `scalar(<$fh>)` and
  `readline($fh)` are refused (D281, and 21a's rule for `scalar`).
- `open(my $fh, '<', \$text)`, a file in memory, is D112's fault (the
  name is a reference): 15 of the census's probes use it, having no
  files to read. It is cheap, and wants a decision.
- 2656 (step 16a's refusal of `say $x <<EOT`) is a fault test now:
  the heredoc after a variable is a list after a handle, as in perl.
- The messages of 1937, 3145, 4818, 4819 and 4827 to 4830 changed with
  what they refuse.

**Tests.** 6400 to 6412 (`same`, and 6410 `warns`) and 6420 to 6433
(what a program exits with: `dies` when 255, `warns` otherwise) from
`t/models/file.py`, in which a file is bytes and a handle a record;
6440 to 6500 the faults, from the model; 6520 to 6608 refusals from a
table by hand (`briefs/step21b-refusals.py`); `runtime/tests/file.c`
(a collection closes a dropped handle's file and writes what it held; a
second open after a collection; a write the system refuses; a message
after the handle read last was collected). 6409 opens 1,500 handles and
drops them, with the stress knob off, so that an `open` meets the
system's limit and collects. **2,490 golden tests, 161 unit
tests, 1,567 statements about perl.**

**Broken on purpose** (`briefs/step21b-mutations.py`): 104 of 115 caught the first time. Eight holes, closed: a handle a sub dropped, with no collection at every allocation (6409, and the runtime's own test run without the knobs too); a handle opened again while it is open for writing (6403); the system's limit on open files, which no test met on a machine that allows 20,000 (a run has 256 now, D282); `printf` to a handle not looked at for a character past ASCII (6500); the end of a file looked for again (6433); `print $x if`, `print $x x 2` and `print $x != 2` taken for a handle (6411). Two lines nothing read, taken out. One breakage nothing can see: `open` worth `true` where perl's is `1`. Run again whole, after the holes were closed and T696 mended: 113 of 114, the 114th that one.

**The census** (`make census`, sorted): the census's probes have no files to read, and 20 of those that stopped at `open` or `<$fh>` open one in memory, `open($fh, '<', \$text)`, which is not in the language: 5 are LOUD (D112's fault, the name being a reference), 15 are refused by design (D110) and moved, with 3 more (2 D270, 1 D55); 2 wait for step 19 and 1 for 21c; none is SAME that was not. **1,349 SAME, 187 LOUD, 1,172 REFUSED (426 for a later step, 746 open), 4 UNJUDGED, of 2,712 run, 2,868 by design, no WRONG**, no probe left SAME.

**What was run on the final tree, and what was not.** Green: `make
check`; `make test` (161 unit tests, 2,490 golden tests, the oracle over
all of them, the census's check, `DIFFERENCES.md`); `make census`,
sorted; `claims.py` (1,567, the 20 that differ each a `roles` row with no
roles perl); `make commits`; `make decisions`; both runs of the
breakages; the hunt. **Not finished when the session ended**: `make
golden-clang` had passed 2,333 of 2,490 with none failed and was still
running; `make sanitize` had not begun on the final tree (the sanitizers
had passed the model's tests of 21b, with poison on and off, before the
review's three amendments, which changed the lexer, the checker and one
line of `runtime/file.c`). Both are the next reader's to run.

**Doubtful or left.**

- No second reader (above).
- **errno is the riskiest thing here.** The language now says what an
  uncaught `die` exits with after any `open`, by three rules read out
  of perl's source and held by 295 programs; a fourth thing that moves
  perl's errno, not yet met, would be a WRONG exit status. Steps 21c
  and 22 add such things (file tests set errno when they fail; `log`
  and `sqrt` of a bad number).
- Nothing was run on a Mac. The error numbers met here (2, 21, 25) are
  the same there; the runtime asks `isatty` rather than assuming 25.
- D279 will be met by ordinary programs; whether to give perl's message
  where the handle is surely alive is Stevan's to say.
- A handle dropped in a block that has ended, and its file opened again
  in the same function, can be a fault (the collector still sees the
  slot), where perl closed the file at the brace.
- A program whose own stdout or stdin is a file it also opens is
  outside D276.
- The order of the two streams and of files on disk while a program
  runs is the runtime's; only what a program reads back, and what it
  has written by its end, is perl's.

#### What the independent review found (21b)

**2026-11-28, by Fable 5.2 in a session of its own that did not build
21b.** `briefs/step21b-review/INDEPENDENT.md` has the account, the
numbers and what stood; its driver and ten files of cases are in
`briefs/step21b-review/reader/`. The driver compares stdout, stderr,
the exit status and, which the builder's hunt did not, every file a run
leaves behind.

**Three WRONGs, one cause** (T697 to T699; D287, the reviewer's default,
Stevan's to overturn): perl takes a handle before the rest of its
statement is worked out, and its stack counts no references.

- **T697.** `print $w drop(), "t";` where `drop` assigns `$w`, the
  handle's one holder: perl writes nothing and warns `print() on
  unopened filehandle`; the compiler wrote `st` to the file. So `say`,
  `printf`, and a handle from an element or through a reference whose
  container the list changes. *Refused*: no item of the list may change
  what gives the handle, as D76 names things (6609 to 6614; 6632 is
  what stays in, with perl's answers).
- **T698.** `open($fh, '<', f())` where `f` assigns `$fh`: perl dies,
  `Can't use an undefined value as filehandle reference`, having made
  its handle before `f` ran; the compiler worked the name out first and
  opened whatever handle `f` had put in `$fh`, another variable's.
  *Refused*: the name may not change the variable, for a `my` too (6615
  to 6618).
- **T699.** `open($fh, '<', defined($fh) ? 'in.txt' : 'nonl.txt')`:
  perl opens `in.txt`, the variable holding its handle by then; the
  compiler opened `nonl.txt`. *Agreed*: `open` is built as its mode's
  builtin of the target assigned its handle **and then** of the path;
  the runtime's three functions take the handle first (6630, `same`;
  6631, the fault for a variable that holds a number, before the name's
  sub is called).

The builder's breakage "the path is worked out after the handle is
made" had put the two in perl's order and been caught only because the
runtime took its arguments the other way round. It is the other way
about now, and five more breakages stand beside it in
`briefs/step21b-mutations.py`, each caught by a test above.

**What stood**: perl's errno (D272), over 1,240 sequences taken whole
and 1,500 by chance; `$!` (D273, D284); a file open twice (D276); the
handle a message names (D279); perl's guess of a handle (D278); 21a's
rules over a file's handle; the files a program leaves.

**Not WRONG, and to be met**: a `my $fh` in a loop's block, written to
and not closed, is D276's fault the second time round when the file is
the same one (`open(my $fh, '>>', 'log.txt')` in a `for`), because the
`print` leaves the handle in a temporary that the collection still
sees; a `close` mends it.

**Mended since** (T700): a frame of the generated code says, while it
is in a call of a sub or in an `open`, which of its slots are in use (the
variables in scope, by the resolver's count for that call, and the
temporaries its statement has made), and a collection empties the rest,
so a handle that only a block that has ended, or a statement that has
finished, still had in a slot is closed before D276 looks, as perl closes
it at the brace (6633 to 6645 `same`, 6646 to 6650 the faults that stay,
for a handle the program can still reach). It costs three stores a call
and a line a function, about 3 per cent on a loop that calls a sub every
time round, and nothing on one that calls none; no rule changed.

**What was run on the final tree** (2026-11-28, `JOBS=3 TIMEOUT=300`,
the machine shared): `make check`; `make test` (161 unit tests, 2,503
golden tests, the oracle over all of them, the census's check,
`DIFFERENCES.md`: `all: 0 failed`); `make golden-clang` (2,503 tests, 0
failed), which the builder had left unfinished; `make sanitize`, both
passes, poison on and off (2,503 tests, 0 failed, each), which the
builder had not run on the final tree; `make census` (1,349 SAME, 187
LOUD, 1,172 REFUSED, 4 UNJUDGED, no WRONG: nothing moved);
`claims.py` (1,579, the 20 that differ each a `roles` row with no roles
perl); `step21b-mutations.py` whole (118 of 119, the 119th the
builder's `open` worth `true`); the builder's `hunt.py` whole (3,453
programs, its README's counts again, nothing).

**Left for 21c**: file tests (`-e -f -d -s`), `unlink`, `rename`,
`mkdir`, `rmdir`, `opendir` and its kin. It must see D276 (a file test
or an `unlink` of a file open for writing sees what perl has written
and the runtime has not), D272 (each sets errno when it fails), and
D282 (a directory per run is there already).

#### 21 merged with 17a, 16d and 22

Merged into main on 2026-11-28, after 17a, 16d, the census's reading,
the examples, the fuzzer's D245 to D247 and step 22 had landed there.
What the merge had to decide: **T700's watermark** (`frame.live`,
`frame.top`) is set before a method call and a `new` as before a sub's
call (the resolver's `sites`; a class's function numbers its `$self` as
its first depth slot and its fields are no slots of a frame, so the
count holds), and `new_N`, the field initialisers and `ADJUST` are
called with their frames unarmed, which keeps every slot (6900, 6901,
each failing with the arming taken out); **D290**: `open(...) or die`
is D260's rule, so `or return`, `or next` and `or last` after `open`
are in, and a modifier after `or die` is refused as D260 refuses it
(6412's model, 6538 a `same` test now, 6902); `do { } while ($l =
<$fh>)` is tested with `defined`, as perl tests it; **T720**, a WRONG
of the merge alone: D245's code for a call for nothing built what a
sub gives back as a list, so `sub f() { return <STDIN> } f();` read
every line, and it builds it as an item given back now (6904); a sub
called for nothing that gives back `(<STDIN>) x N` is D245's fault
(6903, and 4890 lost that line); `RT_TAG_GLOB` is 16, `RT_TAG_OBJ`
keeping 15; the lexer reads `<` after `rand` or `srand` as the operator
D207 refuses, and a heredoc right after `say $x`, `print $x` or `printf
$x` is written to the handle (2656 is 21b's fault test again; T478's
refusal holds for `<<1` and `<<(`). Programs: `docs/briefs/merge-21/`.


#### 21c, the proposal

*As proposed, 2026-12-04; what the review and the build changed is in "21c, as built" below.*

**21c, the proposal** (2026-12-04, Fable 5.2, under Stevan's standing
instruction of 2026-11-27; D399 to D406, each his to overturn). Referee:
perl. Size: medium. What perl does with each line below is from perl
5.42 run on 2026-12-04 (`TRAPS.md`, T976 on).

- **What is in** (D399): the file tests `-e -f -d -s -z -r -w -x`;
  `unlink(NAME)`, `rename(OLD, NEW)`, `mkdir(NAME)` and `mkdir(NAME,
  MODE)`, `rmdir(NAME)`; `opendir(my $dh, NAME)`, `readdir($dh)`,
  `closedir($dh)`. Refused by name, until asked for: every other file
  test (`-l -p -S -b -c -t -o -O -R -W -X -u -g -k -T -B -M -A -C`),
  `stat` and `lstat` (a list of the machine's numbers), `chmod`,
  `chown`, `utime`, `chdir`, `link`, `symlink`, `readlink`, `glob`,
  `rewinddir`, `telldir`, `seekdir`.
- **A file test's grammar** (D400). A minus hard against one of the
  eight letters, and no letter, digit or underscore after it, is a file
  test wherever a value may begin: a named unary operator (D41), its
  operand everything that binds tighter (`-e "a" . "b"` is of `ab`; `-s
  $f > 100` compares the size). With nothing where its operand would
  be, and the expression ending there, it is of `$_` (D330). **Brackets
  do not end its operand**, to perl: `-s($f) + 1` is `-s(($f) + 1)`;
  so a bracket right after a file test whose closing bracket is
  followed by anything that binds tighter than a named unary operator
  is refused (`write (-s $f) + 1`). Refused besides: a file test of a
  file test (perl stacks them: `-f -r $x` is two tests of one file),
  `-e _`, a file test where an operator is wanted (`$x -e $y`, which
  perl reads as a test too, T135), and `-e =>`, a string to perl (as
  today).
- **What a file test gives** (D401): `1` where it holds, the empty
  string where the file is there and it does not, undef where the file
  could not be asked of, with perl's errno set (D272). `-s` gives the
  size in bytes, an Int, 0 for a file of none (T978). The name
  is `open`'s (D275): undef is D48's fault, a NUL or a character past
  ASCII a fault, a handle or any reference D112's fault (perl asks the
  handle's file). `-r -w -x` are perl's own reading of the file's mode
  and owner against the program's user and groups (root reads and
  writes everything, and runs what anyone may run or is a directory),
  ported, not the system's `access`.
- **`-s` and `-z` of a file the program has open for writing are a
  fault** (D402, D276), after a collection has closed every handle
  nothing holds: perl has written what the runtime has not, and the
  other way round. The other six do not turn on what is written.
  `unlink` and `rename` of an open file are the system's, as in perl:
  nothing a program reads after either can tell when a write reached
  the file.
- **`unlink`, `rename`, `mkdir`, `rmdir`** (D403): brackets always
  (D41); `1` or `0`, an Int, and errno set by a failure. `unlink` takes
  one name: an array, a list or anything list-shaped there is refused
  (perl removes each and gives the count; a loop says it), and so is
  `unlink()` (`$_` to perl). A directory is never unlinked (perl: 0 and
  EISDIR, whoever runs it). `mkdir`'s mode is an Int (a fault
  otherwise: perl takes `"0755"` for 755), cut by the umask as the
  system cuts it; `mkdir()` is refused. Each as a statement alone is
  done for what it does, as `close` is.
- **Directories** (D404). `opendir(my $dh, NAME)` is `open`'s shape
  less the mode (D271, D274): the variable holds undef and is given a
  new handle, or holds a handle, whose directory is closed and opened
  again. **One handle is a file's or a directory's, not both at once**:
  `opendir` of a handle whose file is open, and `open` of one whose
  directory is open, are faults (perl dies of both). `readdir($dh)`
  gives the next name, undef at the end; where a list is wanted, every
  name that is left. The order is the system's and `.` and `..` are
  among them, as in perl: a program sorts. A name's bytes are
  characters, as a file's are without `use open` (D280). A `while`'s or
  a `for (;;)`'s test that is a `readdir` assigned is tested with
  `defined`, as a readline is (D212; a file may be called `0`); bare in
  one it is whatever a bare readline is there. `closedir($dh)` is `1`.
  `readdir` or `closedir` of a handle with no directory open is a fault
  (perl warns), and so is any file operation on a directory's handle
  and the other way round. A directory's handle nothing holds is closed
  by a collection, and counts toward the 256 (D282). A sub that gives a
  `readdir` back gives a list (D18).
- **errno and `$!`** (D405). A call of this step that fails sets
  perl's errno; one that works leaves it as it was (perl run with `$! =
  77` before each: T977). `$!` may be read while the last call to set
  errno failed: D273's "the last `open` failed" becomes "the last
  `open` or the last failing call of 21c". `EXPR or die` is D260's
  already.
- **Tests**: the directory per run is there (D282); a test's `# file:`
  headers may name a file in a directory (`# file: d/a.txt=...`), made
  with it. `errno.py` is rerun over every golden test (D272).
- **DIFFERENCES.md**: the rows for file tests and directories leave;
  rows arrive for a file test's brackets, a stacked test, `unlink` of a
  list, the tests cut, and `-s` of a file open for writing. **Census**:
  the probes refused for these words are read again.

#### What the review found (21c and 22d)

A reader who did not write the two proposals (Fable 5.2, 2026-12-04),
given them and perl 5.42, asked for a program that would run, not
fault, and differ: `briefs/step21c-22d-review/README.md`, with 21
probes. Six WRONG, one of the build only, and seven places the text
let an implementer go wrong. (1) `floor` and `ceil` of 10^15 and up
print as floats in perl: an Int only below 10^15 (T989, D410). (2) The
first `localtime` can set errno (T988, D408). (3) A handle held only
by a cycle is never closed by perl (T990): **not mended**, D406. (4)
`-s` of the file stdout goes to (T986, D402). (5) A failing file test
of a name ending in a newline warns (T987, D401). (6) `-s` of an empty
file is 0, mended in the text while the review ran (T978). (7) More
than 256 groups, the build's. Each of the seven ambiguities is a rule
of D400 to D408 as recorded, or a test.

#### 21c, as built

2026-12-04, D399 to D406. **The runtime**: `runtime/dir.c`, which
`rt.c` includes after `file.c`: the eight tests over one `stat`
(`file_ask`), `cando` ported (`file_may`), the four calls, and a
directory as a second thing a handle (`rt_file`) may have open,
closed by the same collection that closes a file. `file.c`'s `open`
faults for a handle whose directory is open. **The compiler**: a file
test is one word of the lexer and a row of `names.ts` like any
builtin (`test: true`), parsed by `fileTest`; `opendir` is built as
`open` is, an assignment to its variable for every walk; a builtin
that gives a list where one is wanted has `list` in its row and is
`lists()` in `shapes.ts`, the one place the checker and the generator
ask; `readsLine` takes a `readdir` for the loop rule (D404).
**Tests**: `briefs/step21c-tests.py` writes t/7100 to t/7224, 125
tests: 17 `same` and 5 `warns` held to perl, 29 faults, 69 refusals,
and 5 more `same` that the breakages asked for. `briefs/step21c-22d-mutations.py`
breaks the two steps 64 ways; the first run caught 57, five tests
were added for six, and one is not caught on Linux (`unlink` of a
directory, where Linux's own answer is perl's). `-r -w -x` were held
to perl by hand under six users with `setpriv` (the tests run as one
user); `-s` of stdout's file by hand. **What changed in the proposal**:
the review's findings above; no `# file:` in a directory (D406).
**Earlier tests**: t/976 and t/978, refusals of a file test since step
3, are `same` tests now; t/977 is refused in other words; t/6585,
t/6586 and t/6588, 21b's refusals of these words, are gone, their rows
skipped in `step21b-refusals.py`.

#### 21d, the proposal as it stands after its review

2026-12-05, Fable 5.2. Stevan asked for the exact mend of T990 as its
own step. It was proposed (the text is kept below, under "the first
proposal"), prototyped, and given to a reader who did not write it.
**The review broke it, and found that T990 is the smaller part of the
problem.** This section is what is now put to Stevan; nothing is
built. **Answered 2026-12-07: (a) to all, D413.** The build waits
for the merge with step 22e's and step 26's proposals. Referee: perl. Size: small.

**What the review found** (`briefs/step21d/review/`, 187 probes, 30
WRONG; the four below were run again by the proposer, perl's output
pasted in `TRAPS.md`, T997 to T1000):

- **A. The exact mend is not exact** (T997). The count is played out
  over what one collection finds unreached. A cycle with no handle in
  it that an *earlier* collection swept is still there, to perl, and
  still holds whatever it pointed at: `my $leaf = { fh => mk("f") };
  tie_to($leaf);` (which puts `$leaf` in a cycle and drops the cycle),
  a collection, `$leaf = undef;`. perl: `size 0`. The prototype: `size
  5`, or the fault, by whether a collection happened to run between.
  Mending it means the count at every collection and a mark that
  outlives the sweep on every live block a dead cycle points at.
- **B. A `my` in an `if`'s test lives, to perl, until the block round
  the `if` ends** (T998). `if (open(my $fh, ">", "f")) { print $fh
  "hello"; }` and then `-s "f"` in the same block: perl `size 0`, the
  build today `size 5`. **No cycle.** The commonest way to open a file.
- **C. What a test made is perl's while the body runs** (T999): `if
  (ig(mk("f"))) { say -s "f" }`: perl 0, today 5. No cycle.
- **D. A `die`'s value is perl's for the whole `catch`**, whatever
  becomes of the variable (T1000): perl 0, today 5. No cycle.

B, C and D are WRONG in the tree as it is, were not known, and no
counting of references mends them: they are places where perl keeps a
value alive that no variable of the runtime's holds. The reviewer does
not claim the list ends there. So the sentence under D276 and D402,
"a collection puts the runtime where perl is", is false in at least
five ways, and the exact mend is a chase after perl's own lifetimes
with no end in sight.

**The rule now proposed** (D406's other mend, which the first proposal
turned down): *a file whose handle for writing was dropped without
`close` is not opened again, or measured, by the program that dropped
it.* The collection still closes the handle and writes what was
printed; the runtime remembers the file (its device and number) until
the program ends, and `open` of it, `-s` of it and `-z` of it are the
faults they are today for a file open for writing, with `close` named
in the message. A handle that was closed with `close` is closed to
perl too, at that line, and nothing changes for it.

**Why this is sound where the exact one was not.** It asks nothing
about when perl frees a handle. Either the program closed it, and
perl did at the same line, or it did not, and then whatever perl
still holds or does not, the program is stopped before it can read or
measure the file. Every one of the 30 WRONG programs is a fault under
it, and the eleven cycles; a prototype of fifteen lines
(`briefs/step21d/prototype-loud.diff`) was run on the four families
and on the earlier probes, with the stress knob and without.

**What it costs**, which is why it was turned down the first time: it
faults programs perl runs right. A sub that opens a file, prints, and
returns without `close`, and a caller that then reads the file, gets
`5` from perl and a fault here (`briefs/step21d/probes/B2.pl`). Of
the 288 golden tests of files and directories, 17 would fault: the
ones written to show that a dropped handle is collected. The example
programs do not move. How often a Perl programmer leans on a handle
closing itself and then reads the file back in the same run is a
guess: sometimes, in short scripts. The message says what to do.

**What it leaves** (said, not hidden): a handle for reading or a
directory's that perl holds longer than the runtime counts toward
perl's limit of open files and not the runtime's (T994: 253 against
400). It takes some 250 such handles to see; it would be recorded in
`DIFFERENCES.md` under "Where the outcome itself is not perl's". And
D279's fault stays as it is.

**How it moves the other files.** `DECISIONS.md`: D413, amending D276
and D402 (their "after a collection has closed every handle nothing
holds" goes: a collection closes, and the file is then barred), and
closing D406's (5). `TRAPS.md`: T993 to T1000 are written already.
The 17 tests become `fault` tests, their expected output by hand; the
probes of all five families join them. `DIFFERENCES.md`: the bullet
of what is not perl's shrinks to T994; a row arrives: "a file written
and never closed, then read back: `close` it", habit, sometimes (a
guess). `LANGUAGE.md`: the sentence "a handle that nothing holds any
more is closed for you" gains "but its file cannot be read back
without `close`". `DESIGN.md`: item 15 leaves.

**The questions, each with its recommendation.**

- **Q1. Which mend.** (a) The loud one above. (b) The exact one,
  grown: the count at every collection with a lasting mark (A), and
  the generator's slots kept alive as long as perl's for B, C and D,
  which turns those into the faults they should be; exact for cycles,
  loud for the rest, and still open to a sixth family. (c) Nothing:
  leave T990 and T997 to T1000 as recorded WRONGs. **(a)**. The rule
  of the project is never WRONG, and (a) is the only one of the three
  that is sound without knowing perl's lifetimes whole. It is also
  the smaller: fifteen lines against a change to the collector and
  three to the generator.
- **Q2. Is a handle for reading barred too?** (a) No: only a file
  written through a dropped handle. (b) Yes. **(a)**: reading a file
  twice shows nothing perl's buffer can change; T994 is the one thing
  left, and (b) does not mend it either.
- **Q3. Until when is the file barred.** (a) Until the program ends.
  (b) Until it is opened for writing again. **(a)**: perl may still
  write what it held back over whatever the second handle wrote
  (T995).
- **Q4. The message.** `open of a file whose handle was dropped
  without close: perl may not have written it yet` and `the size of
  ...`, the same. **As written**, his to reword.
- **Q5. A way back for the common case later**: a handle that never
  left the `my` it was opened into, in a sub that has returned, is
  one perl closed (B2), and the compiler could prove that shape and
  close it for good at the sub's end. **Not now**: it is the chase
  again, begun from the safe side, and wants its own proposal with
  its own review, if programs turn out to need it.

**Not done here.** The loud prototype was not run over the whole
suite or under the sanitizers, only the file and directory tests and
the probes. The reviewer did not try `:repr` classes, typed
containers or modules, which matters to (b) and not to (a).

#### 21d, the first proposal: a handle a cycle holds (withdrawn by its review)

2026-12-05, Fable 5.2, asked for by Stevan ("Propose the exact mend for
T990 as its own step"). Kept as written, for what the review was
given; its recommendation no longer stands. Referee: perl. Size: small in the runtime (one
function of some fifty lines beside the collector's reap), medium with
its tests. What perl does is from perl 5.42 run on 2026-12-05
(`TRAPS.md`, T993 to T996); the probes, a generator of random programs
and a prototype's diff are in `briefs/step21d/`.

**What is wrong today.** D276 and D402 rest on one sentence: perl
"frees a handle the moment its last reference goes", so a collection
that closes every handle nothing reaches puts the runtime where perl
is. That is false of a handle a cycle holds. perl counts references,
never frees a cycle, and so never closes the handle: what was printed
to it waits in perl's buffer until the program ends. The collector
frees the cycle and closes the file. Four things a program can then
see (T990, T993 to T995), each WRONG as built:

- `-s` and `-z` of the file: perl 0 and true, the program 5 and false.
- `open` of it for reading, and a line: perl nothing, the program the
  line.
- `open` of it for writing again: perl's file ends with what the first
  handle held back, written over the second's as perl exits; the
  program's ends with the second's.
- Four hundred handles each in a cycle of its own, with 256 the most
  that may be open: perl opens 253 and the rest fail; the program
  opens 400.

Eleven shapes of cycle were run, and each is WRONG today: a hash or an
array that holds itself; two that hold each other; a leaf held by a
cycle it is no part of; a closure stored in a variable it mentions; a
closure in a hash it mentions; a closure nested in such a one; an
object whose field is itself; a child that holds its parent. Nineteen
ways of dropping a handle with no cycle agree with perl today and are
the other half of the test: an argument, a `shift`, a `delete`, a
cycle broken before the drop, a closure dropped, an object dropped, a
thing that points *at* a cycle, a `die`'s value after its `catch`.

**The rule.** *A handle a cycle holds stays open until the program
ends, as perl's does.* Nothing else changes: with the handle still
open, D276 faults a second `open` of its file when one of the two
writes, D402 faults `-s` and `-z` of it, the handle counts toward the
256, and what was printed to it is written as the program ends,
however it ends. No new fault and no new message.

**How.** At a collection, after the mark and before the sweep, when
`files_reap` finds an open handle that was not reached, and only
then: perl's counting is played out over the blocks not reached.
Every container is one kind of block (an array, a hash, a cell, a
closure, an object, a handle), so it is one loop:

1. Count, for each block not reached, the values in blocks not
   reached that point at it.
2. A block with a count of none is one perl freed at the drop: mark
   it so, take one from the count of each block it points at, and go
   on with any that reach none. The collector's own stack of marks
   holds the work.
3. A handle not marked so is held by a cycle, or by what a cycle
   holds. Its record is cut loose from its block (which is swept with
   the rest) and stays on the context's list, open, until
   `files_release`.

The count lives in the high bits of the block's `marked` word for the
length of the one pass. A block that *was* reached takes no part: if
anything live points at a thing, the thing is live. The cost is one
walk of the garbage, paid only by a collection that finds such a
handle, which a program that closes its files never has.

**Why this is exact, and where it could fail.** Among blocks nothing
live reaches, a block's count of references in perl is the number of
unfreed blocks among them that point at it, since no live thing does.
Freeing in any order from the blocks with none gives the same
remainder: what a cycle reaches. So the rule is exact *if a block
points at another exactly where perl holds a reference*. That is the
whole risk, in two directions:

- **perl holds a reference the runtime has no edge for**: still
  WRONG, as today. None was found: 35 probes, and 400 random programs
  (hashes, arrays and closures in random graphs, one or two handles,
  some edges deleted, some nodes kept or set to undef; 609 runs, 225
  held and 384 closed), the prototype against perl, with the stress
  knob and without: no difference. Not in the random programs, and
  for the build's generator to add: objects and fields, references to
  scalars, typed containers, `my method`, roles, a `die`'s value in
  flight, the blocks of `sort`, `map` and `grep`.
- **the runtime has an edge perl has no reference for**: a handle is
  kept that perl closed, and `-s` of its file faults where perl says
  5. Loud, not WRONG; the same programs would show it, and none did.

**What it does not do.** (1) D279's fault, a `die` with no newline
after a line was read from a handle since collected ("whether perl
still names it is not known"), stays: this step could now know, and
making that exact is its own change (Q4). (2) The memory of a cycle is
still freed, where perl leaks it; only the handle's record is kept.
(3) `open` of `/dev/stdout` (21b's other hole, D406) is not this.

**Tests.** The probes as golden tests: the 19 without a cycle
`same`, the 11 cyclic ones `fault`, each also with the stress knob off.
T994's 253 is `ulimit`'s arithmetic and stays a probe. A model,
`t/models/held.py`: the random programs with objects and the rest
added, and the counting done a third time in Python over the graph
the model itself drew; perl is asked of every program, and the
model's "held" must be perl's 0 and its "closed" perl's 5, or the
model fails (D7: no expected output from the compiler). Breakages:
the count skipped, a closure's captures not counted, a handle kept
without the test, the knob.

**How it moves the other files.** `DECISIONS.md`: D413 on, D276 and
D402 amended ("the moment its last reference goes" is true of what no
cycle holds), D406's (5) closed. `TRAPS.md`: T993 to T996, written
with this proposal. `DIFFERENCES.md`: the bullet under "Where the
outcome itself is not perl's" leaves; one row arrives, an accident
met rarely (a guess): a file whose handle a cycle holds faults when
read or measured, where perl gives stale answers. `DESIGN.md`: item
15 of what is not agreed leaves. The census: no probe is expected to
move.

**The questions, each with its recommendation.**

- **Q1. What becomes of a handle a cycle holds.** (a) It stays open
  until the program ends, as perl's does. (b) It is closed, and its
  file remembered, with a new fault for any later `open`, `-s` or `-z`
  of that file. **(a)**: it is what perl does, D276 and D402 then
  fault by the rules they have, and T994 and T995 come right with no
  rule of their own. (b) needs a second list and a second set of
  faults and leaves T994 WRONG.
- **Q2. Which handles.** (a) Every handle: for writing, for reading,
  a directory's. (b) Only one open for writing. **(a)**: one rule,
  and T994 is of handles for reading.
- **Q3. When the count is played out.** (a) Only at a collection that
  finds an open handle not reached. (b) At every collection. **(a)**:
  a program with no such handle pays nothing, and (b) buys nothing.
- **Q4. D279's fault after a collected handle.** (a) Left as it is.
  (b) Made exact with this step: a handle perl freed is not named in
  the message, one a cycle holds is. **(a)**, for the size of the
  step; (b) is small once this is built and is offered as what
  follows.
- **Q5. The loud mend instead** (D406's other one: every write handle
  a collection closed is remembered and faulted). **No**: it faults
  the program that writes a file in a sub and reads it after, which
  perl runs right, and the exact one cost fifty lines.
- **Q6. Is the evidence enough to build on**, or should the generator
  with objects and the rest be written and run on the prototype
  first? **Build**: the generator is the step's model either way, and
  a difference it finds is a trap and a test before the step lands.

**The review** of this proposal, by a reader who did not write it, is
in `briefs/step21d/review/`; what it found is at the head of the
section above.

#### 21d, as built

2026-12-07, D413. **The runtime**: `files_reap` (`runtime/file.c`),
which closes a handle a collection did not reach, keeps the record of
one that was open for writing on a list of the context's, `dropped`;
`file_open` faults for a file on it, after D276's own test, and
`file_ask` (`runtime/dir.c`) for its size, after D402's; `unlink` of a
file's last name and a `rename` over it take it off. Some forty lines.
Nothing in the compiler.

**Q3, asked twice.** The first rerun of the suite showed what the
proposal had not said: a sub that appends to a log and returns with no
`close` faults at its second call (T1001). Put to Stevan with the
other course (the file written again, only reading and measuring
barred, and the file a program leaves then differing from perl's where
perl holds the handle); he kept the fault.

**Tests.** `briefs/step21d-tests.py` writes t/7300 to t/7349, 50: 45
faults, each expected output worked out in the table (what is printed
first, and the line counted from the text), all right at the first
run; 5 `same`, of what is not barred (a handle closed, `-e`, a file
unlinked or renamed over, a handle for reading). Twenty-six of the
faults are 21b's T700 tests, one way of dropping a handle to a test:
t/6633 to t/6645, t/6900 and t/6901 read the file back and are gone,
and what they guarded is now in the fault's words. Eleven are the
families of T990 and T993 to T1000; seven more are a size, a second
write, a rename, a module's handle (t/6724, now t/7332) and the knob
off. Nine tests that dropped a handle by the way close it now
(t/6408 and t/6409, the model's; t/6632; t/7105, t/7107, t/7221;
t/8200 to t/8203). **Breakages** (`briefs/step21d-mutations.py`): 13,
one of them 21b's dead slots; the first run caught 12, a test was
added for the last (t/7349).

**What it leaves.** T994 (how many handles perl has open), in
`DIFFERENCES.md`. The file of a dropped handle is written at the
collection, where perl may write it only as it exits: nothing a
program can do shows it, the file being barred. A file with two names
of which one is unlinked stays barred, and no program can make one
(`link` is not in the language). D279's fault is as it was.

### 22. Numbers and time

Referee: perl. Size: medium.

The numeric builtins, the bit operators on integers (T46), `rand` and
`srand` (perl's own generator, so a seeded program agrees with perl on
every machine), `time` on a virtual clock in tests.

**Proposed 2026-11-27, by Fable 5.2, working alone overnight in a
worktree of its own (branch `step-22`, from 41a9025) while step 17a is
built on main. Stevan: "I pre-approve all your recommendations, so do
not ask me for confirmation and just keep building". So each question
below is answered by its recommendation, recorded as D200 to D207 by
that standing instruction, each his to overturn. The text is kept as
it was proposed; what the adversarial review found, and D208, follow
it.**

**The size.** The outline says medium, and by `MODELS.md` it is: the
compiler gains rows of `names.ts` (nine named unary operators, one
function, two words with an optional argument, one term) and turns
five rows of perlop's table on; the runtime gains one file,
`runtime/num.c`, of small functions. The risk is not the machinery
but the numbers: which of perl's answers is an integer and which a
float, and where a value's past shows (D35, D36, D40, D45). So the
night builds 22a to 22c and leaves 22d, below.

Everything here about perl was run under 5.42.0 and is in
`briefs/claims22.py` (rows `T470` to `T486` and `22-...`), which
`claims.py` reads. Traps: T46 and T79 from before, and T470 to T486,
found writing this.

**The census**: 37 probes are refused today with "later 22" as the
reason, by the first thing each meets: `int` (12), `time` (10), `&`
(4), `localtime` (3), `abs` (3), `<<` (3), `sqrt` (2); two open ones
meet `log` and `hex`; and seven probes sit in `by-design/` behind
`srand`, which step 11b's table put under D17 (`'srand' is not in the
language`). Those seven move back to `run/` when `srand` is in.

#### The picture

**Every builtin here is a function of numbers the runtime already
reads.** An argument is made a number by D40's rule, or a string by
D24's, or a whole number by the rule `substr` has for a position
(cut toward zero, an Int, T103's fault): each new runtime function is
a few lines over those three readers, and the compiler's part is a row
of the table of names. What has to be decided is, for each of perl's
answers, whether it is an integer or a float, since a value carries
that and prints by it: `int(1e17)` is `100000000000000000` to perl,
where the Num `1e17` prints `1e+17`.

**The bit operators are perl's unsigned 64 bits.** Under `use v5.42`
the `bitwise` feature makes `& | ^ ~` numeric always, and without `use
integer` (not in the language) perl works them on UVs: `~5` is
`18446744073709551610`. The language has no unsigned integer, so an
answer from 2^63 up is a fault, and every answer below agrees.

**`rand` is perl's own generator**, `Perl_drand48_r` (FreeBSD's
drand48, which perl carries in `util.c` so that every machine has the
same one): 48 bits of state, `x = x * 0x5DEECE66D + 0xB`, a value of
`x / 2^48`; `srand(N)` sets `x` to `0x330E + (N << 16)`, N cut to 32
bits. Ported, a seeded program prints what perl prints, here and on the
Mac (T480). **`time` is the C library's clock, or a virtual one**: a
fourth knob, `CURLY_TIME=N`, makes `time` give N, always, and
`t/knobs.sh` sets it for every test, so real time is never used in a
test (the working rule).

#### The language at step 22

22a, the numeric builtins:

- **`int`, `abs`, `sqrt`, `sin`, `cos`, `exp`, `log`, `hex`, `oct`**,
  perl's named unary operators, as `length` is (D41): in brackets or
  not, and without them the argument is everything that binds tighter
  (`sqrt 4 * 9` is 6); with no argument (perl's `$_`) refused, and a
  sign after the name with a blank before it refused as for `length`
  (T94, T485). **`atan2(Y, X)`**, two arguments, in brackets, as
  `substr` is.
- **`int`** cuts toward zero, and gives an Int where perl gives an
  integer and a Num where it gives a float (T470): an Int is itself;
  a Num from -2^63 (not included) to 2^63 (not included) is the Int it
  cuts to; from 2^63 up to 2^64 a fault (perl's unsigned integer); a
  Num of 2^64 or more, or -2^63 or less, is itself, a Num. A string by
  D40 first; it has no past here (T475: `int("0.99999999999999995")`
  is 1 whatever was done with the string before).
- **`abs`**: an Int's magnitude, a fault for -2^63 (perl gives the
  unsigned 2^63, T471); an integral Num's (whole, below 2^53) the Int;
  any other Num's the Num (`abs(-1e17)` is `1e+17`, `abs(-1e15)` is
  `1000000000000000`).
- **`sqrt`, `sin`, `cos`, `exp`, `log`, `atan2`** give a Num, from the
  C library's function of the argument as a double, as perl's own
  does. `sqrt` of a number below zero and `log` of zero or one below
  are faults (perl dies, T481); an infinity is D37's fault
  (`exp(1000)`, which perl prints `Inf`). A result that underflowed,
  or that set the C library's `errno`, sets what D151 keeps, so an
  uncaught `die` after it faults (T472).
- **A negative zero**: given to `atan2`, either argument, a fault
  (T79, T484: perl's answer turns on whether the zero was ever used as
  an integer); and a string whose number is zero and which has a minus
  sign, given to any of the six, a fault (T484: `atan2(0, "-0")` is
  pi, or 0 once the string has been added to). A Num's negative zero
  goes through `sqrt` and `sin` as C has it, and faults where its sign
  would show (here and in `sprintf`, D127).
- **`hex` and `oct`** take the argument as a string (as `.` makes
  one) and give an Int. **What they take is exactly what perl takes in
  silence, and nothing more** (T473): `hex`, an optional `0x`, `0X`,
  `x` or `X`, then hex digits, with one `_` before the first or
  between two; `oct`, blanks first, then `0x`/`x` and hex digits,
  `0b`/`b` and binary ones, `0o`/`o` and octal ones, or octal ones
  alone, with the same `_` rule; no digits at all is 0. Anything perl
  warns of (`Illegal hexadecimal digit`) or stops at in silence
  (`oct("755 ")` is 493, `oct("7z")` 7, `oct("-10")` 0) is a fault,
  and so is an answer past 0xFFFFFFFF (perl warns that it is not
  portable, as for a literal, D38).

22b, the bit operators:

- **`&`, `|`, `^`, `<<`, `>>`, and `~` before a value**, at perlop's
  rows (`<<` and `>>` above the named unary operators, `&` below the
  equalities, `|` and `^` below `&`), and **`&=`, `|=`, `^=`, `<<=`,
  `>>=`**. Each operand is a whole number by `substr`'s rule (cut
  toward zero, an Int, T103's fault for a string whose digits before
  its point are not its number: T475 shows perl's two answers),
  taken as its 64 bits (`-1` is all ones, as perl's IV made a UV is);
  the answer is those 64 bits as perl's unsigned integer, **a fault
  from 2^63 up** (`~5`, `-1 | 0`, `1 << 63`, T474), the Int below.
- **A shift**: the count by the same rule; a negative count shifts the
  other way, a count of 64 or more either way gives 0, as perl 5.42
  does in silence (T476); bits shifted past the 64th are gone (`5 <<
  62` is `2^62`).
- **undef on the left of `|=` and `^=` is 0**, as perl has it in
  silence; on the left of `&=`, `<<=` and `>>=`, and anywhere else, it
  is D48's fault (T477). A reference is D112's fault (perl takes its
  address), a boolean the Int 1 or 0.
- **`&.`, `|.`, `^.`, `~.` stay cut** (T46), and so do `~~` and `^^`.
- **`6 & 3 == 3` is perl's `6 & (3 == 3)`, 0**, with perl's precedence
  and in silence, as perl has it (T486).
- **The file-handle guess grows** (T111, T478): a variable first
  after `say` or `print` and a blank, then `~`, or `<<` hard against
  anything but a blank or `=`, is refused, as perl takes the variable
  for a file handle and dies or does not compile.

22c, `rand`, `srand`, `time`:

- **`rand`, `rand(N)`, `rand N`**: a Num, perl's drand48 times N, N a
  number by D40 (an array is its count, so `$a[rand @a]` is in), 0
  meaning 1, none meaning 1. **`srand(N)`, `srand N`, `srand()`,
  `srand`**: N an Int of 0 or more, a whole Num from 0 below 10^15, or
  a string of digits alone; the seed is its low 32 bits; its value is
  N, or the string `0 but true` for 0 (T479). Without N the seed is
  the runtime's choice (D14), and is the value. A `rand` before any
  `srand` seeds itself first, as perl does. **What perl reads in
  `srand`'s argument is its string** (T479: `srand(-1)` is `srand(1)`,
  `srand(1e-5)` overflows), so anything else is a fault: a negative
  number, a Num that is not whole, a string that is not digits, a
  boolean, undef.
- **`rand` and `srand` without an argument** may stand only where an
  expression ends (`;`, `)`, `,`, `}`, or a modifier): before anything
  else perl takes what follows for the argument (T485: `rand * 2` is
  `rand(*2)`, a glob, and `rand + 1` warns). **`rand(...)` and
  `srand(...)` may be statements** (perl is silent of them, T483).
- **`time` and `time()`**: an Int, the seconds since the epoch, from
  the C library, or `CURLY_TIME` when it is set. It takes nothing, so
  an operator comes after it (`time - $t`); `time(1)` is refused, and
  so is `time;` alone (perl warns it is useless, T483).
- **What perl folds** (D53, T482): `if ($x = int(3.5))` and `if ($x =
  1 | 2)` are refused as `if ($x = 5)` is; `rand`, `srand` and `time`
  fold to nothing, and are tested in silence.

22d, left (D200): `localtime` and `gmtime` (perl's lists and its
string of the date, and for `localtime` the machine's time zone, which
the oracle and the program would have to agree on), `sleep` (which
would move the virtual clock), `times`, `use integer` (signed bit
operators, another meaning for every arithmetic operator), `ceil` and
`floor` from `builtin` (they wait with `trim` and `indexed`).

#### What perl does that the obvious build gets wrong

- **`int(1e17)` is `100000000000000000`** (T470): perl makes an
  integer of a float it cuts, when one holds it. A build that cut the
  double and kept a Num prints `1e+17`. **And `int(-2**63)` is
  `-9.22337203685478e+18`**: perl's test is `value > IV_MIN - 0.5`,
  and that sum is -2^63 again as a double; a build that made every
  cut Num an Int prints `-9223372036854775808`.
- **`abs(-1e15)` is `1000000000000000`, and `abs(-2**60)`
  `1.15292150460685e+18`** (T471): perl takes a Num for an integer
  only below 2^53. A Num through `abs` would fault at D36 for the
  first; an Int through it prints the second wrong.
- **`~5` is `18446744073709551610`** and `-1 >> 1` is
  `9223372036854775807` (T474): unsigned. A build on C's signed
  `int64_t` prints `-6` and `-1`.
- **`"0.99999999999999995" | 0` is 0, or 1** (T475), by whether the
  string has been used as a float; but `int` of it is 1 either way.
- **`1 << 64` is 0, and `8 >> -1` is 16** (T476), where C leaves both
  undefined.
- **`$x |= 5` on an undef is silent, and `$x &= 5` warns** (T477).
- **`say $x ~5;` dies** (T478): `$x` is a file handle there.
- **`srand(-1)` is `srand(1)`, and gives 1** (T479); `srand(2**32 +
  42)` seeds as 42 and gives `4294967338`; `srand(0)` gives `0 but
  true`.
- **`exp($x)` with `$x` = -745.2 leaves errno set**, so `die "x\n"`
  after it exits 34 (T472); a folded `exp(-745.2)` does not, and an
  `atan2` with a tiny result does not either: the C library's own
  business, so the language marks every underflow, and faults there
  where perl may exit 255.
- **`sqrt(-1)` and `log(0)` die** (T481), and are no warning.
- **`atan2(0, "-0")` is pi, or 0** (T484).
- **`rand * 2` is `rand(*2)`** (T485).

#### The questions, each answered by its recommendation

**Q1. The subset (D200).** 22a, 22b, 22c as above; 22d left.
Recommended: what a program computing with numbers needs, each piece
small. Rejected: `localtime` and `gmtime` now (the larger half of the
step, and `localtime` needs the time zone the oracle has); `sleep` (a
virtual clock that sleeps is a decision of its own).

**Q2. `int` and `abs` (D201).** Recommended: perl's integer where
perl gives one, a Num where perl gives a float, a fault where perl's
integer is unsigned. Rejected: always a Num (prints `1e+17` for
`int(1e17)`: WRONG); always an Int (WRONG at -2^63 and past 2^64).

**Q3. The float functions (D202).** Recommended: a Num from the C
library, faults where perl dies, D37 and D151 as for `**`, a negative
zero to `atan2` and a minus-zero string to any of them faults.
Rejected: agreeing with perl's fresh `"-0"` (its answer has a past);
faulting on every Num negative zero in all six (more faults, no more
safety: the zero's sign shows only in `atan2` and `sprintf`, which
fault).

**Q4. `hex` and `oct` (D203).** Recommended: exactly what perl takes
in silence, held to perl by a search over every string of up to four
characters from a 21-letter alphabet (204,205 strings, nothing
differs, `briefs/step22-hexoct.py`); a fault for what perl stops at in
silence. Rejected: perl's silent stop (`oct("7z")` as 7: a program
that means it is rare, and the rule would be perl's toke.c written
again); a fault for `0x` and `_` (perl's own spellings).

**Q5. The bit operators (D204).** Recommended: perl's unsigned answer
where it is an Int, a fault from 2^63; `substr`'s whole-number rule
for operands. Rejected: answers modulo 2^64 as signed (`~5` as `-6`:
WRONG); `use integer`'s signed operators (another pragma, another
meaning for `+`); a fault for a fractional operand (perl cuts in
silence, with one answer).

**Q6. `rand` and `srand` (D205).** Recommended: perl's drand48,
ported; `srand`'s argument an Int, a whole Num or a digit string,
non-negative. Rejected: the C library's `drand48` (macOS's and
glibc's agree, but the language's own is a dozen lines and is perl's
by construction); perl's reading of `srand`'s argument as a string
(`srand(-1)` as 1, `srand(" 42 ")` as 42: rare, and would bring
`grok_number` in).

**Q7. `time` and the virtual clock (D206).** Recommended: the knob
`CURLY_TIME`, a whole number of seconds, which freezes the clock; 0 or
unset is the machine's clock; `t/knobs.sh` sets it to 1800000000.
Rejected: a clock that moves by a second at each read (a loop that
waits for the clock would end, but `time - time` would not be 0, which
it is to perl in every test that runs in under a second); no knob (the
working rule).

**Q8. The grammar (D207).** Recommended: the nine as named unary
operators, `atan2` a function in brackets, `rand` and `srand` named
unary operators whose argument may be left out where an expression
ends, `time` a term; `rand(...)` and `srand(...)` statements; D53's
folding of the new builtins and operators, not of `rand`, `srand`,
`time`; the file-handle guess for `~` and `<<`. Rejected: `rand` only
in brackets (the census has `int rand 6` and `rand @a`); `atan2`
without brackets (perl's, a list operator's, D21's worry).

#### What has nothing to choose

- `int`, `abs` and the rest take one value where one is wanted: an
  array is its count, a hash too (as `length` cannot, D41's note).
- A whole Num from 10^15 to 2^53 printed is D36's fault, from `sqrt`
  as from anything (`sqrt(1e30)` prints `1e+15` under perl).
- `hex(255)` is `hex("255")`, 597: the number made a string first.
- The bit operators and the new builtins are values for every walk
  over names (D76, D57, D69): no new node, so nothing new.

#### The tests

- 22a: a model, `t/models/numfn.py`, Python's `math` (C's `libm`, the
  same functions) and integers, writing `same` tests over edges and a
  fault test for each fault at its edge (`abs(-2^63)`, `int(2^63)` as
  a Num, `sqrt` below zero, `log(0)`, `exp(710)`, `atan2` of a negative
  zero, a minus-zero string, `hex` and `oct` past 32 bits and of each
  kind of bad string, undef, a reference, a die after an underflow).
- 22b: the same model, the operators over operands from both ends of
  the Ints, negatives, fractions, strings, booleans, and every fault
  at its edge (an answer of 2^63, `~0`, a SPLIT string, undef under
  `&=`, a reference, a Num past the Ints).
- 22c: `rand` after `srand`, the model's drand48 checked against
  perl's; `srand`'s value and its faults; `time` under the knob, a
  `new` test where the knob's value shows.
- Refusals from a table by hand, `briefs/step22-refusals.py`.
- Golden numbers 4400 to 4699: 4400s for 22a, 4500s for 22b, 4600s for
  22c and the refusals.

#### How it moves the documents and the census

- `SURFACE.md`: the builtins row In (22); `rand`, `srand`, `time` In
  (22), `localtime`, `gmtime`, `sleep` Later (22d); the bit operators
  In; `&.` and its kin Cut (T46).
- `DIFFERENCES.md`: rows for what a Perl programmer meets: `~0` and
  any unsigned answer a fault, `hex`/`oct` strict, `srand`'s argument,
  `localtime` later; D200 to D207 each cited or listed.
- `DESIGN.md`: T79's `atan2` settled.
- The census: the 37 and the seven should mostly get past; how many
  come through SAME is the build's account.

#### What the review found

**One WRONG in the text, one place where perl warns and the text was
silent, one false statement, one ambiguity, and five notes**
(`briefs/step22-review/FINDINGS.md`, by a reader who did not write the
proposal, given it, the decisions it stands on and perl 5.42: a
separate Claude Code process, Opus, run from the command line, since
this session could spawn no agent of its own; it ran the partial build
read-only beside the text). Each is answered by agreeing with perl,
faulting or refusing, as D208 records; T487 and T489 have the
programs, and `briefs/claims22.py` the rows (`T489`, `R22-...`).

- **1, perl warns: a numeric comparison as an operand of `&`, `|` or
  `^`** (T489): `6 & $y == 3` warns `Possible precedence problem on
  bitwise & operator`; T486 was silent only because perl folds `3 ==
  3` first. Refused, constants too; the assigning forms stay in.
- **2, WRONG as written: `abs` of a string with a point** (T487): perl
  takes it for a float, so `atan2(0, -abs("0.0"))` is pi and
  `abs("1000000000000000.0")` prints `1e+15`. The build had already
  met it (the model's first run, against perl) and gave the Num; the
  text is mended by D208, and both programs are fault tests (4442,
  4456).
- **3, false: the evidence file did not exist** when the review ran;
  it does now (`briefs/step22-hexoct.py`), and the reviewer's own
  check of the text's rule agreed over 245,411 strings. Blanks are
  D40's six; a trailing `_` is a fault in every base.
- **4, ambiguous: `srand`'s value** is the Int the argument's digits
  are, `srand("042")` 42, as built (the model's line has it).
- **5, loud: every `~` of a number not below zero faults**, and with
  it `$flags & ~$mask`. Recorded in `DIFFERENCES.md`, met sometimes.
- **6, `&.5` and `~.5` are perl's string operators** by the longest
  token: refused by name, with tests written hard against (4686,
  4687).
- **7, errno**: cleared before each call, and every subnormal or
  vanished answer noted besides, for macOS's library.
- **8, a shift by -2^63**: in 4501.
- **9, `atan2(` is a list operator to perl**, and the file-handle
  guess holds after it, as the build had it (4692, 4693).

What it tried and found to hold: the assigning forms read late as the
variable; the named unary operators' precedence (`sqrt (4) * 9` is
18); `rand -1`, `rand +1`, `time -1`, `time <<1`; the sequence of
`rand` under perl's merge sort; every path of a negative zero through
the new builtins; `int` of a string with a point over every past;
D53's folding over twelve builtins and operators; the file-handle
guess with `&` before a builtin's name.

#### 22, as built

**Built** (2026-11-27, by Fable 5.2, in a worktree of its own beside
step 17a): 22a, 22b and 22c; 22d is left (D200).

**The runtime** gained one file, `runtime/num.c`, which `rt.c`
includes after `format.c` so that it reads values with the readers
every operator has (`numeric`, `to_str`, `whole_of`, and format.c's
`negative_zero`): `rt_num_int` and `rt_num_abs` (D201), the six float
functions over one reader of a double that faults on a minus-zero
string and one writer of the library's answer that notes an underflow
for D151 (D202), `rt_hex` and `rt_oct` over one reader of digits
(D203), the bit operators over `whole_of` and one check of the
unsigned answer (D204), perl's drand48 (D205) and `rt_time` (D206).
The context gained three words: the generator's state, whether it was
seeded, and the clock, read as a fourth knob, `CURLY_TIME`.

**The compiler** gained rows of `names.ts` and three small things: a
named unary operator may have a form with no argument (`bare`), may
stand alone as a statement (`effect`) and may be one perl does not fold
(`volatile`); a name may be a `term` (`time`), after which the lexer
expects an operator; and five rows of perlop's table are live. The
parser reads `rand` and `srand` bare where an expression ends or before
an operator that cannot begin a value (T488), and refuses a numeric
comparison as an operand of `&`, `|` or `^` (T489). The lexer names
perl's string bitwise operators as cut, and its file-handle guess takes
`~` and `<<`. No new node: every walk already knew `apply`, `binary`
and `unary`.

**The builder's defaults**, each Stevan's to overturn: the refusal of
`6 & 3 == 3` with constants (D208 (1)); `rand` refused before `lt`,
`eq` and the other word operators, which perl reads as operators, since
the lexer has made them words there; the virtual clock's value in
`t/knobs.sh`, 1800000000, and that the census runs under it too, so a
probe that printed the time would be judged against perl's real clock
(none does); a seed of the runtime's own for `srand()` from the time,
the process and a monotonic clock.

**Found building it** (with the model's first run against perl): T487,
`abs` of a string with a point is perl's float (the review found it
too), and T488, the operators perl reads after a bare `rand`.

**The evidence**: `briefs/step22-hexoct.py`, the rule of D203 held to
perl over 204,205 strings, nothing differing; and the compiled `hex`
and `oct` held to that rule over the 2,138 strings of up to three
characters it takes (every value as the rule's) and 150 it refuses
(each a fault). The model's drand48 agrees with perl's over seven seeds
and 42 draws (4600), and the runtime's with both.

**Tests**: 4400 to 4402 (`int` and `abs`, the float functions, `hex`
and `oct`), 4500 and 4501 (the bit operators, the shifts and the
assigning forms) and 4600 (`rand` and `srand`) from `t/models/numfn.py`;
4601 and 4602 `new` tests of the clock (the knob, and with it off);
4603 by hand with perl's answers; the faults 4440 to 4477 (22a), 4540 to
4558 (22b), 4640 to 4655 (22c) and the refusals 4660 to 4697 from a
table by hand (`briefs/step22-tests.py`); 2,292 golden tests in all,
160 unit tests (one of the lexer's mended: `&`, `<<`, `|=` and `<<=`
are in), 1,445 statements about perl, 86 of them this step's.

**Broken on purpose** (`briefs/step22-mutations.py`, the runtime and
every pass): 73 of 77 caught the first time. Two were a hole, the same
one: nothing showed that perl does not fold `rand`, `srand` and `time`
(`if ($x = rand(1))`), and 4603 has it now. Two change nothing a
program can see: errno is never set on this machine's library where
the answer is not also subnormal or vanished, which the runtime notes
anyway; and a seed past 32 bits shifts its high bits out of the
generator's 48. The second run, after the hole was closed: 75 of 77,
the two that nothing can see.

**The census** (`make census`, then `--sort`): of the 37 probes that
waited for step 22, **18 are SAME now**, 1 LOUD (`~0`, D204), 7 wait for
22d (`sleep` 4, `localtime` 3), 4 are refused by what comes next in
them (open), and 7 are refused by design behind older decisions (`my
$a` in four of pvm's bitwise probes); three open probes are counted
for 22d now, by `use integer`; of the seven moved back from `by-design/`, which step 11b's
table had put behind `srand`, two are SAME and five are refused by D55
(`my $a`), and moved again. Three open probes became SAME and three
LOUD (`"AB" | "  "`, which perl warns of). 19 moved to `by-design/`
(D55 9, D38 4, D19 2, D17, D204, D208). **1,323 SAME, 182 LOUD, 1,212
REFUSED (402 for a later step, 810 open), 4 UNJUDGED, of 2,721 run;
2,859 by design; no WRONG**, and no probe left SAME. The table's rows
for `int`, `abs`, `sqrt`, `time`, `rand`, `&` and `<<` went; rows for
22d, D204, D207 and D208 came.

**What is doubtful or left**: the oracle and the census see perl's
real clock and the program's virtual one, so no `same` test may print
the time; `%e %f %g`'s libc is not the only one that matters now:
`sin`, `cos`, `exp`, `log` and `atan2` are the C library's, and the
tests print them to 15 digits, which glibc and macOS's library should
agree on but which no one has run on the Mac; macOS's library sets no
errno, so the D151 fault there rests on the subnormal test alone; 22d.

#### 22d, the proposal

*As proposed, 2026-12-04; what the review and the build changed is in "22d, as built" below.*

**22d, the proposal** (2026-12-04, Fable 5.2, under Stevan's standing
instruction of 2026-11-27; D407 to D412, each his to overturn). Referee:
perl. Size: small. What perl does is from perl 5.42 run on 2026-12-04
(`TRAPS.md`, T976 on).

- **`gmtime`** (D407): perl's nine numbers where a list is wanted
  (seconds, minutes, hours, day of the month, month from 0, year less
  1900, day of the week, day of the year, 0), each an Int, and its
  string where one value is (`Thu Jan  1 00:00:00 1970`). A named unary
  operator; with no argument, of `time`. The argument is a number as
  any operator reads one; a Num is cut down to the whole number below
  it, as perl cuts it (`gmtime(-1.9)` is two seconds before 1970).
  **From the year 0 through the year 9999**: outside that, a fault
  (perl goes on to years of nine digits, and at the far ends gives
  undef and a warning, or a year that is not the time's). A sub that
  gives one back gives a list (D18).
- **`localtime`** (D408): the same, in the machine's time zone, by the
  C library's `localtime_r`, as perl's is within those years; the zone
  is `TZ`'s or the machine's. `%ENV` cannot be written (D216), so a
  program cannot move it. The tests' environment has `TZ=UTC` (a new
  line of `t/knobs.sh`), and a test of another zone says so in `# env:`
  with a POSIX rule (`EST5EDT,M3.2.0,M11.1.0`), which needs no file of
  zones.
- **`sleep`** (D409): `sleep(N)` or `sleep N`, a named unary operator
  that may be a statement alone; gives the whole seconds, an Int. Under
  the virtual clock (D206) it waits for nothing and moves the clock on
  by them, so `time` after it says what perl's says; without, it
  sleeps. A Num is cut to its whole seconds (perl: `sleep(1.9)` is 1);
  below zero a fault (perl warns and gives 0), and from 2^31 on.
  `sleep` alone, forever to perl, is refused.
- **`floor` and `ceil`** (D410), which `use v5.42` brings in from
  `builtin`: named unary operators, an argument always (perl does not
  compile one without). The C library's, of the argument as a double,
  as perl's are: an Int beyond 2^53 loses its last digits, as in perl.
  A whole result below 2^53 is an Int, as `abs`'s is (D201), a zero
  with a minus stays the Num it is, anything else is the Num.
- **`times` is cut** (D411): four numbers of the machine's that no two
  runs agree on. Refused by name.
- **`use integer` is cut** (D412), and D16's "until a step proposes
  it" ends: another meaning for every arithmetic operator.
- `trim` and `indexed` stay Later (step 16's row and the prelude's).
- **DIFFERENCES.md**: rows for the years of a date, `times`, `sleep`
  alone; the row for dates leaves. **Census**: as 21c.

#### 22d, as built

2026-12-04, D407 to D412. **The runtime**: `runtime/date.c`, which
`rt.c` includes after `dir.c`: `date_of` (the floor, the bounds, and
for `localtime` the library's errno kept), the string and the list,
`sleep` on the virtual clock, `floor` and `ceil` with D410's rule in
`whole_or_num`. **The compiler**: five rows of `names.ts`, two of them
with `list` (as `readdir`, step 21c), and `scalar` of such a word
marking it one value (`one: true` on the node). `times` joins the cut
words. **Tests**: `briefs/step22d-tests.py` writes t/7250 to t/7294,
45 tests, three zones among them (UTC by the knob, `EST5EDT,M3.2.0,
M11.1.0` and `IST-5:30` by `# env:`); t/7224 is D410's Int, written
with 21c's late tests so that no number moved. t/4696 and t/4697, 22's
refusals of `localtime` and `sleep`, are gone. **What changed in the
proposal**: 10^15 for 2^53 (T989); `localtime`'s errno (T988); the
bound is the argument's, so `localtime` prints the years -1 and 10000
at the edges, as perl does. **Not seen here**: a Mac's C library,
whose `localtime_r` and whose errno after `tzset` are its own; perl on
that machine uses the same library, so the two should agree, and
nothing here has run it.

### 25. Gradual types

Referee: perl, through the erasure. Size: large, twice. 25a is built
(2026-12-03, D365 to D373); its account is in `PLAN.md`. What follows
is the proposal as it was put, answered and amended.

#### 25: the proposal (agreed 2026-12-03, D365 to D372)

**Answered** (Stevan, 2026-12-03, each question put to him in turn):
(a) to all eight, as the review amended them. Q1 is D365, Q2 D366
(`Bool` beside `Str`, one top), Q3 D367, Q4 D368, Q5 D369 (and
narrowing by flow pencilled in: "I think we will need it"), Q6 D370,
Q7 D371, Q8 D372 (25a first, then 25b, 25c, 25d). Building 25a waits
for his word. The proposal as it was put:

*Nothing here gives a Perl program a new meaning. A file with no
annotation compiles as it does today; a file with one is not Perl
until it is erased, and erased it is the Perl it was written over.
One Perl form gains a refusal and a fault: `my CLASS $x`, which perl
has and which was refused whole until now (T945). Eight questions,
each with options and a recommendation. **Reviewed adversarially the
same day, by two readers (`briefs/step25-review/`, T942 to T954): no
WRONG at this step, four holes and eight gaps that would each be one
at step 26. The text below is as the review amended it, and "What the
review changed" at its end lists the amendments; two of them move a
recommendation (Q4, Q5) and are yours to confirm.** The step's Size
line was not compared with the workbench's `MODELS.md`, which this
session could not read.*

**What Chalk gives, and what it doesn't** (read at `perigrin/chalk`
11fc88d, 2026-11-30). It gives the vocabulary: the spine `Int <: Num
<: Str`, with Boolean, Undef and the references beside `Str` and not
under it; `Maybe[T]` as the one union, written as rules and not as
edges (`TypeLibrary.pm`, `is_subtype`, `join_types`, `meet_types`,
about 150 lines); and a test that derives each edge from perl
(`t/bootstrap/lattice-edges-hold-in-perl.t`). It gives nothing of
this step's subject: Chalk has no annotation, checks no declared type
and erases nothing, and its formal paper lists "design optional type
annotation system for Perl" as future work. Its types are inferred
over a graph to choose a machine representation, which is step 26's
neighbour and not step 25's. A third of its lattice is what was cut
here (dualvars, v-strings, globs, formats), and it has no type for a
class's name, a container's elements or a sub's arguments.

**Three rules the whole proposal hangs from.**

1. **Erasure is deletion.** `curlyc --erase` writes the file with
   each character of an annotation made a blank, but a newline, which
   is kept (T944), so every line and column is where it was and a
   message of perl's names the line the source has. A type has no
   comment inside it. A class's name is erased as any type is.
2. **A type refuses or faults, and does nothing else.** If the
   compiler accepts `P`, it accepts `erase(P)`, and the two print the
   same up to the point where `P` stops on a type. No conversion, no
   dispatch, no default comes from a type. This is what keeps perl
   the referee.
3. **A program with no annotation is untouched.** Every test, example
   and census probe there is today compiles to what it compiles to
   now. The census does not move.

**What perl does with each candidate syntax**, each run under 5.42.0
on 2026-12-03:

| Program (after `use v5.42;`, and `use experimental "class";` where it has a class) | perl |
|---|---|
| `my Int $x = 5; say $x;` | dies compiling: `No such class Int at x.pl line 2, near "my Int"` |
| `class Point { field $n :param :reader; } my Point $p = Point->new(n => 3); say $p->n;` | `3`: `my CLASS $x` is Perl already when the class exists, and means what it means erased |
| `sub f(Int $x) { $x } say f(1);` | dies compiling: `A signature parameter must start with '$', '@' or '%'` |
| `class C { field Int $n :param; ... }` | dies compiling: `syntax error ... near "field Int "` |
| `my (Int $a, Str $b) = (1, "x");` | dies compiling: `syntax error ... near "Int $a"` |
| `for my Int $i (1..2) { say $i }` | dies compiling: `No such class Int` |
| `my $x : Int = 5; say $x;` | dies compiling: `Invalid SCALAR attribute: Int` |
| `sub f($x) : Int { $x }` | dies compiling: `Subroutine attributes must come before the signature` |
| `sub f :returns(Int) ($x) { $x }` | dies compiling: `Invalid CODE attribute: returns(Int)` |
| `sub f($x --> Int) { $x } say f(1);` | dies compiling: `Illegal operator following parameter in a subroutine signature` |
| `sub f($a, $b = $a --> 3) { "$a $b" } say f(5);` | `4 1`: a default, `$a-- > 3` |
| `class Point { sub max { 3 } } sub f($a, $b = $a --> Point->max) { "$a [$b]" } say f(5); say f(2);` | `4 [1]` then `1 []` |
| `my $x = 10 / 2; my $y = 2 ** 3;` and each one's flags, by `B` | `5`, `8`; both are floats to perl (NV), not integers |
| `my $f = (1 == 2);` as a string, as a number, and that number as a string | the empty string, `0`, `0` |

So an annotated file given to perl unerased dies as it compiles, in
every form but two, `my CLASS $x` and `for my CLASS $x` of a class or
package that exists, and those mean the same. No form is a WRONG
waiting. The review reran every row and ten forms more
(`briefs/step25-review/erasure/f5-table/`): `returns` after a
signature, after a name and on an anonymous sub, `Maybe[Int]`, and a
class's name in a signature, a list and a `field` all die compiling.
"Dies" is once a signal: stock perl 5.42.0 exits 139, printing
nothing, on `my Point $p = 3;` above the declaration of a `Point`
with a field (T945), so no check reads what perl says of an unerased
file.

**Q1. The syntax.**

- (a) **The type before the variable**, which is perl's own place for
  it (`my Dog $spot`) and Perl 6's: `my Int $n = 0;`, `my (Int $a, Str
  $b) = ...`, `for my Int $i (...)`, `field Int $n :param;`, `sub
  f(Int $x, Str $s = "a")`. **A return's type after the signature,
  with a word**: `sub f(Int $x) returns Int { }`, `method m returns
  Str { }`, and the same on an anonymous sub. Recommended. A type can
  stand in a place where perl allows only a sigil or a brace, so the
  parser needs no guess, and a class's name used this way is Perl
  before it is erased.
- (b) The type after, with a colon, as TypeScript: `my $n : Int`.
  perl reads that as an attribute, and the language has attributes
  in the same place (`:param`, `:reader`, `:isa`, `:export`): two
  things in one spelling.
- (c) Types in comments (`my $n = 0; #: Int`). Nothing to erase and
  no change to the oracle, which is the simplest thing that could
  work; but a comment that can refuse a program is a second language
  in the margins, and `DESIGN.md` has said "erased" since D2.

Turned down inside (a): Perl 6's `-->` in the signature for the
return. It is Perl already: the table's two rows are programs perl
runs today, and taking `-->` would mean refusing them or guessing.
`returns` refuses nothing.

**Q2. The names** (25a's; Q8 has what waits).

`Int`, `Num`, `Str`, `Bool`; `Any`, every scalar value, and what a
variable with no annotation is; `Maybe[T]`, a `T` or undef;
`ArrayRef`, `HashRef`, `CodeRef`, with nothing said of what is in
them; and the name of any class or role of the program. Subtyping is
`Int <: Num <: Str`, a class under its parents and the roles it does,
`T <: Maybe[T]`, and everything under `Any`. `Bool` is beside `Str`,
not under it, as in Chalk.

- A class, a role or a package may no longer be named `Int`, `Num`,
  `Str`, `Bool`, `Any`, `Maybe`, `ArrayRef`, `HashRef` or `CodeRef`: a
  new refusal of a Perl program, as D341's names are, and a row in
  `SURFACE.md` and `DIFFERENCES.md` (rare; that rating is a guess). A
  package is in it because `package Int { }` is accepted today and
  makes `my Int $x` Perl unerased (T946). The names are not reserved
  words: a sub, a method or a hash key called `Int`, `Maybe` or
  `returns` is accepted today and stays so (rule 3).
- A class's name is tested as `isa` tests it, not by a tag: an
  instance of a class with a representation carries its
  representation's tag (T954). Whether such an instance is also an
  `ArrayRef` (perl's `reftype` says `ARRAY`, and `@$s` works) is not
  decided here; recommended yes, since nothing is converted.
- **`Bool`'s place is a judgement here, not a finding.** Chalk moved
  it out from under `Str` because `false` is the empty string
  directly and `0` by way of a number (the table's last row agrees).
  That matters to Chalk, which converts. Under Q3's answer nothing is
  converted, so `Bool <: Str` would be sound; it is kept apart because
  `my Str $s = ($a == $b)` is more likely a mistake than a wish. Say
  if you would rather have it under.
- One top, not Chalk's two. Chalk keeps `Unknown` (not worked out)
  apart from `Scalar` (worked out, and wide) because it infers. Here
  nothing is inferred for a variable, so the two would be one thing
  with two names until step 26.

**Q3. What a type is while the program runs.**

- (a) **The value's tag.** `Int` is the runtime's Int; `Num` an Int
  or a Num; `Str` either or a string; a class's name an object of it
  or of a subclass. Recommended: the check is one comparison, and it
  is the only reading under which step 26 can keep an `Int` in an
  `int64_t`.
- (b) By value, as Chalk's paper has it: the string `"42"` is an
  `Int` because it goes to a number and back unchanged. Each check is
  then a parse, and knowing a variable is `Int` says nothing about
  how it is held.
- (c) A type that converts what it is given. Rejected outright: it
  breaks rule 2, and D36 shows where (a whole Num of 10^15 made an
  Int prints differently).

What (a) costs, plainly: `my Int $n = 10 / 2;` compiles and faults
as it runs (as amended, Q4), because `/` gives a Num whatever its
value (perl's own flags say the same in the table), and is written
`int(10 / 2)`. And a `5` that came from a division and reaches an
`Int` through untyped code faults, though no Perl program could tell
it from an integer.

**Q4. Where typed meets untyped.** Every expression has a type the
checker works out from the tree: a literal's, an operator's or
builtin's result (a new column of `names.ts`), a typed variable's, a
typed sub's return, `Class->new`'s; and `Any` for everything else (a
variable with no annotation, an element, a call of an untyped sub, a
method call). A value of type `S` reaching a place declared `T` (a
`my`, an assignment, a parameter, a `returns`, a field):

- (a) **`S <: T`: accepted. `S` is `Any`: accepted, and the tag is
  tested as the program runs, a fault that names both types. A `Num`
  reaching an `Int`: tested likewise. Anything else: refused, naming
  both.** Recommended, as the review amended it. Untyped code calls
  typed code and the other way with no ceremony, which is what
  "gradual" promises; and where the compiler already knows the answer
  is no, or only maybe, the program says what it meant (`// 0`, `+
  0`). The `Num` into `Int` is the one narrowing with no spelling:
  the first text said `int( )`, and `int` gives a Num past the Ints
  (`int(1e20)` prints `1e+20`, T947), as `abs` does, so its only
  sound row is `Num`. Making `int` fault there would change programs
  with no annotation (rule 3).
- (b) A test wherever the types overlap (`Maybe[Int]` into `Int`,
  `Str` into `Num`). Fewer refusals, more faults; and step 26 exists
  to turn faults into refusals. The amendment to (a) is one case of
  this, taken because it has no other way out.
- (c) No tests, as TypeScript: `Any` goes anywhere unlooked at.
  Rejected: an `Int` would then be a hope, and step 26 could build
  nothing on it.

The operators stay as they are in this step: `$s + 1` with `$s` a
`Str` compiles, and faults by D15 if the string is no number. Turning
those into refusals is step 26's.

**Q5. Undef.** `Int` does not hold undef; `Maybe[Int]` does.

- (a) **A typed scalar that is not a `Maybe` has an initialiser**
  (`my Int $n;` is refused), **and a `Maybe[T]` becomes a `T` through
  `//`**: `$m // 0` is an `Int`, `$m // die "..."` is an `Int`.
  Nothing follows an `if (defined $m)`. Recommended. **And, by the
  review: a typed variable of the file, read in a named sub or a
  method, is tested there as an `Any` is** (T942). Such a sub is
  compiled before anything runs and can be called before the `my`
  has, when perl hands it undef. Having an initialiser is not being
  initialised, and both readers found it.
- (b) Narrowing by flow, so that inside `if (defined $m) { }` it is
  an `Int`. What every typed language grows, and machinery: the tree
  has no flow form (D6). A later part, if programs ask.
- (c) No `Maybe` in 25a: what can be undef stays untyped. Simplest;
  it leaves out every "found or not" return.

**Q6. A reference to a typed variable.** `\$n` hands untyped code a
way to write to `$n` unchecked.

- (a) **`\` of a typed scalar is refused**, a `my`, a parameter or
  a field (T954: each can be written through today). Recommended for
  25a. A closure over one is fine: its writes are in the source,
  where the checker reads them.
- (b) The variable's cell carries its type and tests each write
  through a reference. Sound and general, and a cost on every cell.
- (c) Allowed and unchecked. Rejected, as Q4 (c).

**Q7. The file's name, and the referee** (`DESIGN.md`'s open item
14).

- (a) **It stays `.pl`.** Recommended, as a guess. One kind of file;
  given to perl unerased it dies compiling and never means something
  else (the table); and the checks already choose a referee by what
  a test contains (a role, a `:repr`).
- (b) A new extension for a file that carries annotations. Honest
  about what is Perl; two kinds of file, and a rename the day a
  program gains its first type.

The referee is perl, through the erasure, and D7 needs care here
because the compiler now writes the oracle's input. Three checks,
together:

1. `t/checks.py`, not the compiler, holds `erase(P)` to `P`: they
   differ only in runs that are blank in the one and match the
   grammar of a type, or `returns` and a type, in the other.
2. perl runs `erase(P)`, and that is the `.expected` of a `same`
   test.
3. The compiler compiles `erase(P)` too, and its output is `P`'s
   (rule 2).

An erasure that ate part of a string would pass 1 only if the string
looked like a type, and would then fail 3. Each check is to be broken
on purpose before it is trusted. Two more, from the review:

4. `--erase` of a file with no annotation is the file, byte for
   byte, over every test, example, benchmark and probe there is.
5. Where perl compiles `P` unerased (a file whose only types are
   classes'), it prints of `P` what it prints of `erase(P)`.

What the five do not hold, and the review said: a compiler that read
every type and then ignored it would pass them all on every `same`
test. Those tests prove the erasure; only the tables of refusals and
faults prove a type. And what (a) costs: the name no longer says
which files perl can take, so everything that hands a `.pl` to perl
erases first (the oracle and `differences` in `t/checks.py`, the
census, `tools/bench.py`, `tools/guts/build.py`, `claims.py`, the
fuzzer, each module of a test's directory, and the referee of
representations, which must erase before it translates). Each fails
loudly if forgotten; it is still seven places, and the best argument
for (b).

**Q8. How the step is cut.**

- **25a**: Q1 to Q7 as answered: scalars, parameters, returns,
  fields; the names of Q2; `--erase`; the referee. A sub's call is
  held to its signature's types. Recommended as the whole of the
  first part.
- **25b**: what is in a container: `my Int @a`, `my Str %h`,
  `ArrayRef[Int]`, `HashRef[Str]`. It turns on one question that 25a
  can leave alone: an array handed to untyped code can be given
  anything, so either an array carries its element type and tests
  each write (a word on every array, and D339 already calls that
  step 26's), or each read into a typed place is tested and the
  annotation promises nothing. Proposed after 25a, with numbers.
- **25c**: a method call through a typed receiver; an override held
  to what it overrides; a role's required method with types; a type
  for a sub's arguments and return (`CodeRef` with insides).

Cutting 25b and 25c altogether is allowed, as cutting always is; 25a
alone is a language with types on its scalars and its signatures.

**What 25a builds.** The parser reads a type in the places of Q1 and
keeps its span; `names.ts` gains the type names and a result type for
each operator and builtin; a new pass, `types.ts`, after the
resolver, works out each expression's type and makes Q4's three
judgements; the code generator emits one call at each tested place,
and the runtime gains that one function; the driver gains `--erase`.
Size, by my reading: large, and smaller than 17a.

**The result types are the dangerous table.** A wrong row (say `+`
on two `Int`s given as `Int` when the runtime can hand back a Num)
costs nothing visible in this step and is a WRONG in the next, when
tests are removed on its word. So 25a builds a knob with it, as the
collector's stress knob: under `CURLY_TYPE_CHECK_ALL` every typed
place is tested as the program runs, proven or not, and a failure
where the checker said "proven" is the compiler's fault, not the
program's. `t/knobs.sh` sets it for every test. The rows themselves
are to be confirmed against the runtime and D35 before building, not
taken from Chalk's table, which describes perl (`Int + Int` can be a
float there, and here it is an `Int` or D23's overflow fault). Nor
from a guess: the review ran the guesses and six were wrong (T947,
T948, T953). `int`, `abs`, `**`, `/` and unary minus follow the
value, and are `Num`; `length` of undef is undef here as in perl, so
its row turns on its argument's type, an `Int` of what cannot be
undef and a `Maybe[Int]` otherwise; `&&`, `||` and `//` give one of
their operands, so each is a join (`false && 5` is the Bool); `open`
gives the Int 1 or undef and never a Bool; `srand(0)` gives the
string `0 but true`; unary `+` gives its operand as it was; a line
read is undef at the end. So each row is read from the runtime's C,
and held by a program that runs the operator over the edge values
under the knob. That one row is confirmed
(2026-12-03): `rt_add`, `rt_sub`, `rt_mul` and `rt_neg` return through
`rt_int` or fault when both operands carry the Int tag, `rt_mod`
returns an Int whatever it is given, and eleven edge programs print
what perl prints up to `9223372036854775807 + 1`, which faults
`integer overflow` where perl prints `9223372036854775808`. Two
things the reading showed besides: a `Bool` is the Int 1 or 0 to
arithmetic (D47), so `Bool + Bool` is an `Int`; and a whole Num
below 2^53 added to an Int gives an Int (D35), so `Num + Int` is a
`Num` only in Q3's sense, an Int or a Num.

**How it moves the documents.** The census: not at all (rule 3), and
`make test` holds that. `SURFACE.md`: "What the erasure removes"
gains its first rows, and the refused class names of Q2 one row.
`DIFFERENCES.md`: that same row, and rows for `my CLASS $x`, which
perl has and the step takes in on terms perl does not set (T945):
`my Dog $spot;` with no initialiser is refused, a value that is no
`Dog` faults where perl carries on, and perl's list form, `my Dog
($a, $b)`, is refused for Q1's. Every other decision of the step goes
under "Decisions that say nothing here". `LANGUAGE.md`: a section on
types. `DESIGN.md`: open items 13 (the syntax of a type) and 14 (the
extension) close.

**Tests.** `same` tests, annotated, refereed as Q7; a table of
refusals and a table of type faults, each worked out by hand, with
perl run on the erasure of each fault to show it would have carried
on; the breakages; and every existing test run once more with the
knob set.

**What the review changed** (2026-12-03; `briefs/step25-review/
FINDINGS.md`, T942 to T954). Above, in place: rule 1 and the newline;
the table's heading and its "every form but one"; packages among
Q2's refused names; Q4's `Num` into `Int`; Q5's read in a named sub;
Q6's fields and parameters; Q7's two more checks and its cost; the
rows that were guesses; `DIFFERENCES.md`'s rows. And these, which
the first text did not have at all:

- **A typed variable is written five ways and no other** (T949,
  T950): `=`; `OP=`, checked as `$v = $v OP e`; `++` and `--`,
  checked as `$v = $v + 1`; a list assignment; and a builtin whose
  row in `names.ts` says what it writes to which argument (`chop`
  and `substr` with four arguments a string, `open` a handle, and
  since step 20 `s///` and a changing `tr` a string, T955),
  checked as an assignment of that. So `chop` of a `Num`, `++` of a
  `Bool`, `$n =~ s/5/7/` of an `Int` and `open` into anything typed
  are refused.
- **A list assignment tests each typed target as the program runs**,
  a value that is not there being undef, unless the right side is a
  written list of as many items, each one a subtype (T943). The same
  for each binding of `for my T $v`.
- **A `returns` sub returns one value, wherever it is called**
  (T943, T951). Each `return` in it has an expression, checked
  against the type as any place is, and a `return` that hands back
  other than one value is a type's fault as it runs; a bare
  `return;` is refused, and is written `return undef;` in a `returns
  Maybe[T]`. A last statement that is an expression is a return of
  it, as D18 has it; reaching the end any other way is a type's
  fault.
- **A parameter is tested inside the sub as it is entered, and a
  `:param` field as the object is made, whoever calls** (T952). A
  call's own check, by position, is a refusal the compiler may add
  where it can see the sub and no argument is list-shaped; it is
  never what the sub trusts.
- **A row's result may turn on its arguments' types** (T948), which
  one column of a table cannot say: a small function for each such
  row.

What the review means for the size: the checker is not "work out a
type, compare at five places". It is every way the language writes a
variable or leaves a sub, each with a row. Still large and not more
than that, by my reading; but the list of places is now the
proposal's spine, and the first text had half of it.

Three refusals the review expects to hurt, none a hole: `my Bool $ok
= 1;` `return 1` from a `returns Bool`; and `while (my Str $line =
<STDIN>)`, which must be `Maybe[Str]` and is then no `Str` inside the
loop without Q5 (b). The last is the strongest case yet for
narrowing by flow, or for leaving what is read untyped in 25a.

**After step 20** (2026-12-03). Step 20 (`tr`, `split`, `s///`,
D351 to D364) landed on main while this was being agreed, with the
numbers this proposal had taken: its decisions are now D365 to D372
and its traps T941 to T954, renumbered before the merge. What step
20 built that 25a must have rows for, each run under perl and the
merged compiler (`briefs/step25-review/after-step20/`, T955):

- **`s///` and a changing `tr` write their place, a string.** `my
  $n = 512; $n =~ s/5/7/;` leaves the string `712`, and `my $q =
  0.5; $q =~ tr/5/0/;` the string `0.0`, which is true where the
  number is false. So they are writes of D368's fifth kind, a `Str`
  into the place, and are refused of an `Int`, a `Num` or a `Bool`.
  `s///` stores only when something was replaced (D352 of step 20),
  which a checker cannot know, so it is refused whether or not it
  would.
- **`s///`'s value is the count, an Int, or the false Bool when
  nothing matched** (perl says `is_bool` of it; `codegen.ts` writes
  `rt_int(n)` or `rt_bool(0)`): neither `Int` nor `Bool`, so `Any`.
  `my Int $c = ($s =~ s/,/;/g);` is tested as it runs, and faults on
  a miss.
- **`s///r` with no match gives the value it was handed, as it was**
  (`codegen.ts`, `held`), an Int still an Int: its row is the join
  of `Str` and its subject's type, one more row that turns on an
  argument (T948).
- **`tr`'s count is an `Int`, `tr///r` a `Str`, and `split` where
  one value is wanted an `Int`.** A `split` where a list is wanted
  gives strings, which is 25b's to use.
- Nothing of the erasure moves: other delimiters for `tr` and `s`
  are cut (D358 of step 20), and a changing `tr` or `s///` on `$_`
  or a loop's variable is refused (D360), so no new alias is open.
  `qr` (20d, outlined) will want a type of its own when it comes.

**Left to step 26**, unchanged: removing the tests a type proves
needless and holding a proven `Int` unboxed; D18's fault and D15's
as refusals; narrowing D172's set of methods by the receiver's type;
`:repr(INT)` and its kin (D339).
