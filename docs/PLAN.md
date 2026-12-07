# Plan

Ghuloum's incremental approach: the compiler works and its tests pass at
the end of every step, and each step adds one feature. Steps are sized to
be a session or two each.

Each step not built is an outline, proposed with options when it's
next. Where each stands is the table below, and nowhere else (D331).

[`TRAPS.md`](TRAPS.md) lists, by step, the programs where the obvious
implementation would be WRONG. A step's proposal starts from its rows,
and adds an adversarial review of its own before the build: someone
who didn't write the proposal, with perl to hand, trying to break it.

Read [`DESIGN.md`](DESIGN.md) first. Where a step meets an **(open)**
item, propose options to Stevan before building (see `CLAUDE.md`).

Each step carries a **Referee** line and a **Size** line, as the
workbench's do (`docs/PROCESS.md` and `docs/MODELS.md` there). In this
language the referee is perl wherever the step's tests are of kind
`same` (D10), so the line usually reads `Referee: perl`. A step that
is an exception to D2 names its own.

**Where the built steps are** (D322, 2026-11-29): the proposal, review and "as built" text of every built step is in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md), under its original heading. A reference elsewhere to "`PLAN.md`, step N" or to a section of it, for a built step, means that file. This file keeps a stub for each built step and the full text of what is open. The one-line index of headings is `INDEX.md` (`make index`).

## Where the steps stand

One row for each part of a step that is built, or not, as a whole
(D331). A state is one of: **built**; **begun**, some of it built and
the rest waiting; **proposed**, written out and waiting for Stevan;
**next**, the one to propose now; **outlined**, an outline here and
nothing more. When a step lands, its row changes here first;
`CLAUDE.md`'s Status says the same in prose, and `t/checks.py steps`
holds the two together. `make decisions` draws this table as the
browser's Steps view.

| Step | What | State |
|---|---|---|
| 0 | Scaffold: `say 42;` | built |
| 1 | Integer arithmetic | built |
| 2 | Num, division, `**`, numeric literals | built |
| 3 | Strings | built |
| 4 | Booleans, undef, comparison, logic | built |
| 5 | Lexical scalars, assignment, blocks, `if` | built |
| 6 | Loops | built |
| 7 | The collector | built |
| 8 | Subs | built |
| 8b | The limit on recursion, measured as well as counted (D68, T1002) | proposed |
| 9 | Arrays and lists | built |
| 10 | List operators, `$_`, list returns | built |
| 11a | Interpolation | built |
| 11b | The census | built |
| 12 | Hashes | built |
| 13 | References and nested data | built |
| 14 | Closures | built |
| 15 | `die`, `try`, `catch` | built |
| 16 | Strings, the rest, and 16d | built |
| 17a | Classes, as perl 5.42 has them, and class methods | built |
| 17b | Roles | built |
| 17c | Representations and the construction protocol | built |
| 18a | Modules: files, `use`, packages (D344 to D346) | built |
| 18d | Modules: imports, `:export` and a list on the `use` (D349, D350) | built |
| 18b | Foreign functions (D329) | outlined |
| 18c | Curly modules used from Perl (D343) | outlined |
| 19 | Regexes: matching | built |
| 20a | Regexes: `tr` (D351, D358, D362) | built |
| 20b | Regexes: `split` (D351, D356, D357, D359, D363) | built |
| 20c | Regexes: `s///` (D351 to D355, D360, D361, D364) | built |
| 20d | Regexes: `qr`, `\Q$x\E`, named captures (D351) | outlined |
| 21a | stdin, `@ARGV`, `%ENV`, `exit` | built |
| 21b | Files and handles | built |
| 21c | File tests, `unlink`, `rename`, `mkdir`, `rmdir`, directories (D399 to D406) | built |
| 21d | A file whose handle was dropped and not closed (D406, T990, T993 to T1000) | proposed |
| 22a | Numeric functions | built |
| 22b | Bit operators | built |
| 22c | `rand`, `srand`, `time` and the virtual clock | built |
| 22d | `gmtime`, `localtime`, `sleep`, `floor`, `ceil`; `times` and `use integer` cut (D407 to D412) | built |
| 22e | Numbers: the operators' Int branch in place | proposed |
| 23 | The prelude, in the language | outlined |
| 24 | Examples: those that don't wait built, the actors wait for 29 | begun |
| 25a | Gradual types: scalars, parameters, returns and fields, checked and erased (D365 to D373) | built |
| 25b | Gradual types: what is in a container (D374 to D382): 25b-i, named containers, and 25b-ii, references | built |
| 25c | Gradual types: method calls, overrides, a requirement's return (D383 to D390) | built |
| 25d | Gradual types: narrowing by flow (D391 to D398) | built |
| 26 | Gradual types: put to work, the proven tests not made | proposed |
| 27 | Roles, what step 17 doesn't take | outlined |
| 28 | The metaobject protocol | outlined |
| 29 | Concurrency | outlined |
| 30 | Tooling | outlined |

## Proposed layout

The workbench's, with these differences. `CLAUDE.md` has the layout
as built; what is here and not there is still to come.

| Path | |
|---|---|
| `bin/curlyc.ts` | The driver: `curlyc -o out file.pl` |
| `compiler/src/` | `lexer.ts`, `parser.ts`, `ast.ts`, `resolver.ts` (step 5), `checker.ts`, `codegen.ts`, `names.ts` (the one table, D29), `errors.ts` |
| `compiler/tests/` | Unit tests per pass |
| `runtime/` | `rt.h`, `rt.c`, and a file per subsystem as they come (`gc.c`, `str.c`, `re.c`); `tests/`, C programs that call it directly |
| `lib/` | The prelude and the libraries, in the language (step 23 on) |
| `t/` | Golden tests `NNN-name.pl` and `.expected`; `run.sh`; `checks.py`; `checks/`, the oracle check's own tests; `models/` |
| `t/census/` | Other people's probes and their verdicts (step 11) |
| `examples/` | Ports; each with a `.expected` is a golden test |
| `docs/` | These documents, and `LANGUAGE.md` |

There is no `t/referee/` until a step needs one: perl is the referee.

## Steps

Each step says what it adds, what it decides, what tests it adds, and
what it leaves out on purpose.

### 0. Scaffold: `say 42;`

Built. The scaffold: the driver, a lexer, parser and code generator for `say 42;`, a C runtime, the golden-test runner and the oracle check. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 1. Integer arithmetic

Built. Integer arithmetic: Ints, `+ - *`, the faults on overflow, and the models that hold the compiler to perl. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 2. Num, division, `**`, numeric literals

Built. Num, division, `**` and numeric literals: D35's rule for which operations are done on whole numbers and which on doubles. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 3. Strings

Built. Strings: Unicode scalar values, `.` and `x`, string and numeric comparison, `substr`, `index` and the string-as-number rules (D40). The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 4. Booleans, undef, comparison, logic

Built. Booleans, undef, comparison and logic: the boolean kind (D47), D48's undef faults, `&& || //`, `? :` and the word operators. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 5. Lexical scalars, assignment, blocks, `if`

Built. Lexical scalars, assignment, blocks and `if`: the resolver, `my`, the assigning operators and `++`/`--`. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 6. Loops

Built. Loops: `while`, `until`, `for (;;)`, labels, `last` and `next`. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 7. The collector

Built. The collector: a mark over every slot of every frame and a sweep of the heap's list, with its three knobs and the cap. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 8. Subs

Built. Subs: named subs with signatures, calls, `return`, context, and the limit on depth. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

#### 8b: the limit on recursion, measured as well as counted (D68's mend; proposed 2026-12-07)

*Nothing here gives a Perl program a new meaning. A program that recurses
to the limit today and dies by a signal, with nothing said, would fault
`recursion too deep` instead. Every other program does what it does
today, at the same depth. Three questions, each with options and a
recommendation. **Not yet reviewed adversarially.** The Size line was not
held to the workbench's `MODELS.md`, which this session cannot read.
Size, by my reading: small. A field in the context, four lines in
`rt_enter` and `rt_run`, and their tests. The risk is in where the stack
is measured from, not in the size.*

**What it is for.** D68 promises that past a limit, recursion is a fault.
The runtime keeps that promise by a count: each open frame counts 16
bytes a slot and 1,024 besides, and the next call past 4 MB faults. The
count is sound only while every C frame takes no more than it is counted
for, which leaves the other half of the 8 MB stack for whatever the
deepest frame calls. Step 22e's review found it is not so under clang
(T1002). The C compiler at `-O0` gives each temporary stack room of its
own, so a function's frame grows with its length. A sub long enough
that recurses to the limit runs off the stack before the count runs
out, and dies by SIGSEGV, exit 139, nothing said: none of D13's three
ways to stop. The Mac's compiler is clang.

- **How far the count is off** (`briefs/step8b/frames.py`). Every
  program of the tree that compiles, 2,252, was built under gcc and
  clang at `-O0`, and each generated function's frame read from its
  prologue against what `rt_enter` was told:
  - under clang, **533 of 7,572 subs, in 44 programs, take more than
    they are counted for**, the worst 6,144 bytes beyond its slots
    against the 1,024 allowed (`examples/grey-matrix.pl`, a method of
    918 lines of C). A recursion of it to the limit would want about
    21 MB of an 8 MB stack;
  - under gcc, 13 subs in 4 programs, the worst 1,456 beyond. That
    stays within the stack, but the count no longer bounds it;
  - the file's own function (`curly_main`) takes up to 411 KB under
    clang (`t/301`, 24,005 lines of C). It is open once, at the
    bottom, and that is within the half left over.
- **The programs** (`briefs/step8b/stack.sh`, the review's programs
  under an 8,176 KB stack): today, under clang, a sub of 52 statements
  that recurses to the limit dies by SIGSEGV, as do 250 and 2,000, where
  gcc faults. With step 22e's operators in place, clang dies from 15
  statements, and gcc from 250. 10 of the 24 runs die by the signal.

**The facts it turns on.**

1. **The runtime calls no generated code** (D83). So at any moment the
   C stack is the program's frames end to end, from `rt_run` down,
   and below the deepest one only what it calls in the runtime.
2. **The count is not of the stack** (D68, on purpose). It is of frames'
   bytes, kept in the context, so that it means the same wherever frames
   come to live when step 29 decides whether a call stays a C call.
3. **The stack can be read where it is.** `__builtin_frame_address(0)`
   in `rt_enter` is the address of `rt_enter`'s own frame, just below
   the frame of the function that called it, under gcc and clang, with
   or without ASan (whose locals are elsewhere, but whose frames are
   not): under clang with ASan and UBSan, the 52-statement sub faults
   `recursion too deep` with the prototype, where today ASan reports
   `stack-overflow`. On x86-64 and arm64, the machines the language is
   built for, the stack grows down; this was run on x86-64 only.
4. **The check is made after the C frame is made**: a generated function
   has its frame before its first statement calls `rt_enter`. So a
   frame is measured as it already stands, and what the check must
   leave below it is the deepest frame's calls into the runtime (a
   fault's message, a collection), which D68's half of the stack
   already leaves.
5. **Every test that knows the number knows the count's**: `t/944`
   (3,742 calls, and the next faults) and `runtime/tests/deep.c` (4,096
   frames of no slots, on frames that are not on the stack). A frame
   no larger than its count reaches the count first, so neither moves
   unless the measure runs out first.

**Q1. How the limit is made sound.**

- (a) **The stack measured beside the count.** `rt_run` notes where the
  stack begins (`stack_top`, a field at the end of the context, so
  that nothing before it moves), and `rt_enter` faults
  `recursion too deep` when the count or the measured stack passes the
  same 4 MB, whichever comes first. A program whose frames fit their
  count faults where it does today, at the same depth under both
  compilers. One whose frames do not faults where the stack says, with
  the same words and line. Prototyped (`briefs/step8b/prototype.patch`):
  - the golden suite, 4,359 tests, none failed under gcc or under clang;
  - the 24 runs of `stack.sh`, 24 faults and no signal; `t/944` at its
    numbers; and under ASan, as fact 3 says;
  - the cost, counted by valgrind on `calls`, `trees` and `closures`:
    0.66% to 1.09% more instructions, under both compilers. CPU time on
    this machine moved by more than that, either way.
- (b) **The stack measured instead of the count.** One number, and
  `rt_enter`, `rt_leave` and the unwinding keep no tally. But the depth
  at which a program faults would then differ by compiler for every
  program, `t/944` and `deep.c` would have to stop knowing the number,
  and D68's reason for counting frames (fact 2) is gone.
- (c) **The count made to cover the frame.** The generator tells
  `rt_enter` more for a longer function, at a bound per line of C
  measured for each compiler. Under clang that is up to 18.7 bytes a
  line in `frames.py`'s table. That keeps D68 whole, but its bound is a
  measurement of today's compilers, which a new version can make wrong
  without a word. And clang's bound would cut the depth of every long
  sub by its share, the ones that fit today with them.
- (d) **A larger stack**: the program's body run on a stack the runtime
  makes. D68 turned it down for step 29 to choose. And a larger stack
  only moves the line: the count would still not bound a frame.

**Recommended: (a).** It is the smallest mend that makes the promise
true under any compiler, and it changes nothing for a program whose
frames fit. It keeps the count, and with it the depth that does not
move between compilers and the tests that know it. The measure can only
fault where the count would have let the stack run out first.

**Q2. What D68 says after.**

- (a) **D68 amended, its text kept**: "the count is of frames' bytes" with
  "and the stack is measured besides, from where `rt_run` began, against
  the same limit: the count is not a bound on what a C compiler makes of
  a frame (T1002)". And among what step 29 must say: a stack of its
  own for a task gives that task its own top. `DESIGN.md`'s two
  paragraphs follow it. `LANGUAGE.md`'s "about 3,700 calls deep for a
  small sub and fewer for a large one" stays true.
- (b) A new decision beside D68, D68 left as written. Two places to
  read for one limit.

**Recommended: (a).**

**Q3. A single frame larger than what is left.** The check is made
after a frame is made (fact 4). So one generated function whose frame
alone is larger than the half of the stack left over would still run
off it before the check. Under clang that is a function of about
240,000 lines of C, six times the largest in the tree (`t/305`'s file
function, 40,254 lines).

- (a) **Said, and nothing built**: the models keep a program to about
  three thousand statements, and the largest frame in the tree is 411 KB.
- (b) The generator refuses a function past a size it can count. That
  is a bound per line of C again (Q1's (c)), for no program the tree
  has.

**Recommended: (a).**

**How the build would be held.**

- **Golden tests** (fault tests, the expected output worked out by
  hand): T1002's bounded program (perl prints `24`; here `recursion too
  deep`), and subs of 52 and 250 statements that recurse to the limit
  (`stack.sh`'s), run under `make golden` and `make golden-clang`.
  Today, under clang, the 52 and the 250 die by the signal.
- **The runtime's own test** (`runtime/tests/`): a C function with a
  large frame (an array on its stack, used so it is kept) that recurses
  through `rt_enter` with few slots counted, until the fault. Under both
  compilers, it must say `recursion too deep` with the line, and never
  die by a signal. And it must go red with the measure taken out (a
  signal, exit 139).
- **`deep.c` and `t/944` as they are**: the count still reaches them
  first. `make sanitize`, and the suite under gcc and clang.
- **Breakages**: the measure taken out (the new tests die); the measure
  against a limit of 64 bytes (every program faults at once, which
  `stack.sh`'s prototype run showed); `stack_top` taken somewhere other
  than `rt_run` (the depth moves, and `t/944` sees it).
- The census, `SURFACE.md` and `DIFFERENCES.md` do not move.
  `DIFFERENCES.md`'s row, "about 3,800 calls for a small sub today",
  stays true.

**What it unblocks.** Step 22e's Q4 recommends this first. With it,
what an inline copy adds to a frame is measured like any other part of
it, and 22e needs no count of its own.

### 9. Arrays and lists

Built. Arrays and lists: `my @a`, elements, `$#a`, list assignment, `push` to `splice`, `foreach`, and the freeze. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 10. List operators, `$_`, list returns

Built. List operators, `$_` and list returns: `return LIST`, `join`, `reverse`, `for`/`map`/`grep` with `$_`, and `sort` with perl's merge ported. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 11a. Interpolation

Built. Interpolation: variables, elements and array slices in double-quoted strings. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 11b. The census

Built. The census: other people's probes held to perl, with a verdict each, and `make census`. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 12. Hashes

Built. Hashes: `my %h`, elements, `exists`, `delete`, `keys`, `values`, slices, loops over a hash and the freeze, and a hash parameter. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 13. References and nested data

Built. References and nested data, in four parts: 13a elements through a reference, 13b the whole container, 13c references to scalars, 13d references in a string. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 14. Closures

Built. Closures: subs with no name, calls through a reference, `\&name`, `__SUB__`, and the capture rules (D160 to D166). The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 15. `die`, `try`, `catch`

Built. `die`, `try` and `catch`, `warn`, STDERR, and the unwinding runtime. The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 16. Strings, the rest

Built. Strings, the rest: `q`, `qq`, `qw` and heredocs, `sprintf` and `printf`, `ucfirst` to `chop`, and 16d (POD, `__FILE__`, case escapes, `substr` of four, the census's reading asked for). The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md); the counts of the time are in [`STATUS-LOG.md`](STATUS-LOG.md).

### 17. Classes

Referee: perl, and for roles a perl with Stevan's roles (D181).
Size: large, and split (D185).

D19: `class`, `field`, `:param`, `:reader`, `method`, `ADJUST`,
`:isa`, `new`, method calls, `isa`, `SUPER::`. A missing method is a
fault, and so is an unknown constructor argument. A field is a slot
of the object, never a copy. From `perlclass`, each to be run under
5.42 first: a parent's fields are not visible in a subclass (T56); a
`:reader` on an array field is list-shaped (D18); `:writer` makes
`set_x`, not `x`; a lexical method is called with `->&`; `:isa` loads
its parent, so a parent the program doesn't define is refused (D20).
Traps: T52, T56.

**Roles, from the start** (Stevan, 2026-11-25). He wants roles to be
a key part of the object system, and not left for the metaobject
protocol, so this step's proposal takes them up beside `class`
instead of leaving them to step 27. What is decided is D180 to D185
(2026-11-27, below); the rest is the proposal's. Read five of
Stevan's repositories first, all public (a session clones them with
`add_repo`):

- `stevan/p5-roles-algebra`: `ROLE_ALGEBRA.md`, an algebra of role
  composition for `feature 'class'` (every class and role built from
  a proto-role; composition that never fails, and a resolution step
  apart from it; two methods or fields the same only when they come
  from the same package); `SLOTS.md`, the same algebra over slots;
  and tests of it against Moose, Moo, Role::Tiny, Object::Pad and the
  mop (`t/`, `bin/conformance-report`).
- `stevan/p5-core-role-tests`: programs written for roles in core,
  `role Name { }` and `class Name :does(...)`, with the roles they use
  in `lib/`.
- `stevan/p5-MOP` (CPAN's `MOP`, added 2026-11-27): a metaobject
  protocol for Perl 5. `MOP::Role` is a package seen as a role: its
  name, version and authority, the roles it does, its methods,
  required methods and slots, each to add, get, delete and alias;
  `MOP::Class` does `MOP::Role` and adds superclasses and the `mro`;
  `MOP::Method`, `MOP::Slot` with its initializer, and `MOP::Util`'s
  `compose_roles` and `inherit_slots`. Tests in `t/`, by role
  (composition, method and slot conflicts), class, method and slot.
- `stevan/p5-UNIVERSAL-Object` (CPAN's `UNIVERSAL::Object`, added
  2026-11-27): what Stevan calls the *instance construction protocol*.
  `new` hands its arguments to `BUILDARGS`, which makes them one hash
  of names and values; `BLESS` calls `CREATE`, which takes an empty
  instance from `REPR` and fills each slot `SLOTS` names, from the
  arguments or the slot's initializer, and blesses it; then every
  `BUILD` runs, the root class's first; `DEMOLISH` the other way at
  destruction. `UNIVERSAL::Object::Immutable` makes the instance
  read-only. Its tests build instances on a scalar, an array, a
  reference, a code reference and a regex as well as a hash
  (`t/030-instance/`, `t/040-immutable/010-repr-types.t`).
- `stevan/Cor` (added 2026-11-27): "Initial prototype of Cor Object
  System for Perl", 2020, a compiler from a class syntax to Perl that
  targets the two above, so **the one place the lowering this step
  needs has been done**: from `class`, `role`, `has` and `method` to
  the construction protocol and composed roles. **It was written in
  the early days of the Corinna spec work** (Stevan, 2026-11-27), so
  it has what was still being debated there, the twigils (`$.x`,
  `$!x`) and the `module` keyword: read it for the lowering, not the
  syntax. It parses with
  `PPR` (perl's grammar as regexes, widened for slots) into an AST
  and writes a `.pmc` beside each `.pm`, which perl loads in its
  place. The syntax: `module Name;` before the units of a file; `class
  Name VERSION isa A does R, S { }` and `role Name does R { }`; `has
  $x = DEFAULT;`, `has $.x` (given to the constructor) and `has $!x`
  (refused there), with a type before the name parsed and not yet
  used; `method m;` required, `method m :ro($x);` and the traits `ro`,
  `rw`, `wo`, `reader`, `writer`, `accessor`, `predicate`, `clearer`,
  `method m : private (...)`; `const NAME = EXPR;`; a slot read in a
  method by its own name. What it writes (`t/010-compiler.t` has a
  whole class, expected): a package with `@ISA`, `UNIVERSAL::Object`
  when no parent is named; `%HAS`, each slot's initializer a sub, a
  parent's slots copied in; a `BUILDARGS` made from the slots, which
  dies `Illegal Arg` for a private one; `@DOES` and
  `MOP::Util::compose_roles` at `BEGIN`; `$self` added to every
  signature; every slot in a method body rewritten to
  `$self->{q[$x]}`, so its instances are hashes; a private method a
  lexical code reference. **A `:REPR` attribute was planned for the
  other representations** (Stevan, 2026-11-27) and not written:
  nothing in the repository's history mentions it. **Its state**: `master` (2020-06-10) is the
  newest and fullest; the branches `slittle/compiled-methods`,
  `slittle/private-methods` and `slittle/use-statements` (March 2020)
  are older states, all merged into it, with nothing of their own.
  The first commits were the same design under other names (`Static`,
  then `Builder`, then the AST). What is unfinished is types: parsed
  into `TypeReference`s, which the compiler does not read. Its tests
  were read, not run.

**What Stevan decided of them** (2026-11-27, D180 to D185). Both are
Perl-specific implementations, to adapt and not copy: most of
`p5-MOP`'s API is usable here, with adaptations and new names; the
representation types of `p5-UNIVERSAL-Object`, an instance that is a
scalar, an array, a hash and so on, with a construction protocol a
class can hook into at each part, are a feature (D180). **Roles are
refereed by a perl with Stevan's roles** (D181), below. **The runtime
holds the core of the object system, bootstrapped** (D182): `class
Object`, `role Role` and `class Class`, where `Class` does `Role`,
`Role` and `Class` are subclasses of `Object`, and `Object` is an
instance of `Class`, the piece `p5-MOP` leaves implicit by taking a
package's stash to be its class's instance; every class and role a
program declares is an instance of `Class` or `Role`, created
internally. That is classes and roles done, from a user's point of
view; the metaobject protocol, the API that shows those instances to
a program, stays step 28's (D183: introspection at run time, never
mutation, never wrapping or replacing a method at run time).
`DEMOLISH` is left out until something needs it (D184). **The step
is split** (D185), below.

**perl 5.42 has no roles** (run 2026-11-25: `role Eq {` is a syntax
error, and `:does(...)` is `Unrecognized class attribute does`;
claims `17-role` and `17-does`), and **no representations**: its
object is of the reftype `OBJECT` whatever its fields (`$o->{x}` dies
`Not a HASH reference`), `bless` of one dies `Can't bless an object
reference`, and nothing between `new` and `ADJUST` chooses or makes
the instance; a `sub new` in a class replaces the constructor with
the warning `Subroutine new redefined`, which D15 makes a fault
(claims `17-reftype` to `17-new`, run 2026-11-27). So both are
exceptions to D2 (D5). Roles have their referee (D181);
**representations have none yet**, and the sub-step that builds them
proposes one, or a model, or that they erase to a program perl runs.

**The referee for roles** (D181). Stevan's branch,
`stevan/perl5`'s `slittle/roles-v3-pr`, implements the roles algebra.
**It is blead's, not 5.42's**: it was cut from blead at 5.43.10
(2026-03) and has merged blead since. Its roles are thirteen commits
of Stevan's (`1dec215`, "class: roles v3 -- algebraic composition
with conflict detection and 'does'", and twelve that fix CI, move
the tests to `t/role/` and follow a macro blead renamed), the first
of them 41 files, 7,100 lines in and 2,500 out. Applied to perl
5.42.0's source as they are (2026-11-27), 135 of the first commit's
213 hunks are refused, and 10 of the other twelve's 61:

- **Most are generated files**, made again rather than patched:
  `perly.tab`, `perly.act` and `perly.h` (`regen_perly.pl`, which
  takes bison 2.5 to 2.7 or 3.0 to 3.8; the cloud machine's is 3.8.2),
  `keywords.c` and `keywords.h`, `opcode.h` and `opnames.h`,
  `embed.h` and `proto.h` (`regen.pl`).
- **Sixteen are source, ported by hand**: `class.c` 9 (the largest
  is the change of a field's index to one relative to its class,
  made absolute when the class is sealed, against a `class.c` that
  differs from blead's by 258 lines), `perly.y` 3 (the grammar of
  `role`, whose context moved: `perly.y` differs by 997 lines), and
  one each in `pad.c`, `hv.h`, `gv.c` and `B::Deparse`. The two in
  `Module::CoreList` are blead's version and are dropped.

So "a patch could be extracted and `patchperl` used" holds, but the
patch is a port to 5.42.0, not an extraction. The port was
recommended over building the branch as it is, which would referee a
role program's every other construct by a perl that is not 5.42
(`toke.c` alone differs by 3,154 lines), and **Stevan picked it**
(D186).

**The port, as built** (2026-11-27; `tools/perl-roles/`, whose
`README.md` has the whole account). **The hunks were the small part
of it.** The roles code stands on blead's own rework of classes since
5.42.0: a method's `$self` processed as a signature parameter, its
accessors built through the signature functions, `SAVEt_PADSV`, no
pad SV for a field. So the patch is four layers on 5.42.0's source:
blead's class layer (31 of the 32 commits from v5.42.0 to the branch's
base that touch `class.c`, `pad.c` or their headers, six of them
tree-wide cleanups taken for those files alone, and `cb60726e`
skipped, which respells 5.42's `Unrecognised parameters` message);
three commits of blead's signature functions, for those files alone
and **without `OP_MULTIPARAM`** (`3c2e3561`, which runs every
signature by new code: Curly holds signatures to 5.42 closely); the
eleven roles commits, without the one that follows a macro blead
renamed and the one that bumps `Module::CoreList`; and the port's own
mending (`role` in 5.42's grammar, `force_word` as 5.42 calls it,
two hunks of blead's that the roles commit itself carried put back
as 5.42.0 has them, `B::Deparse`'s version left alone, two tests
that fail on the branch too: an `is_deeply` no `t/test.pl` has, and
`role` and `does` missing from `Deparse-core.t`'s list). The generated files are
made again by `regen.pl`, `regen_perly.pl` (bison 3.8.2) and
`regen/keywords.pl`. **The patch is `tools/perl-roles/roles-5.42.0.patch`**,
58 files, applied by `patch -p1` to the 5.42.0 tarball, by
`tools/perl-roles/build.sh` (which checks the perl it installed has
roles) or by `patchperl` through the plugin beside it; the two make
the same tree.

**Checked**: the branch's `t/role/` (10 files, 233 tests) and perl's
`t/class/` pass; perl's own suite, run whole from the tarball and
the patch, passes all of its 1,339,352 tests but one that fails on
stock 5.42.0 on the same machine (`lib/perl5db.t`, for want of
manual pages); Curly's oracle check holds all 1,950 golden tests
with the roles perl as the oracle; and every
statement `claims.py` makes about perl 5.42, 1,101 of them, holds
under the roles perl but three: `17-role` and `17-does`, which are
roles, and `17-method-count`, below. **Where it
is not 5.42.0**: what blead's class layer fixed (an array field
initialised from an empty list, refaliasing a field, thread cloning,
a reader after a strict error) and one message, the argument count
of a `method` with a signature, which counts `$self` (`got 1;
expected 2` where 5.42.0 says `got 0; expected 1`; claim
`17-method-count`). Curly faults a wrong count, and a fault is not
caught (D13), so no program can print it.

The roles perl is a second oracle, named by `CURLY_PERL_ROLES` when a
sub-step uses it, asked only of a program with a role in it, and not
run by `make test` until 17b makes it so. The environment's setup
script builds it after 5.42 (D334, 2026-12-01; `build.sh` takes about
three minutes on four cores), and names it `CURLY_PERL_ROLES`.

**A first cut of the split** (D185; the proposal may change it):

- **17a, classes as perl 5.42 has them** (D19, the paragraph above),
  with the bootstrap in the runtime from the start (D182), since
  every class is an instance of `Class`. Referee: perl 5.42.
- **17b, roles**: `role`, `:does`, composition by the algebra.
  Referee: the roles perl (D181, D186), built (`tools/perl-roles/`).
- **17c, representations and the construction protocol** (D180).
  Referee: a translation to blessed packages, run by perl 5.42 (D338,
  `tools/repr-referee/`).

Step 27 keeps whatever of roles 17b does not take, and step 28 the
API (D183).

#### The proposal (begun 2026-11-27)

**Begun while step 14 is built in another session, so nothing here
leans on closures**: a method is a named sub, and `sub { }` in a
method waits for 14. Its traps are T400 to T421 (`TRAPS.md`, "Found
proposing step 17"), each a row of `briefs/claims17.py`, about 150
programs run under perl 5.42.0 and the roles perl. **Size**: large, as
the line above says, and 17a alone is about 13a's: a new kind of value
in the runtime, a new kind of call, and every walk over names learning
what a method call may reach. The questions are Q1 to Q8 below, each
with a recommendation, and **Stevan took every recommendation**
(2026-11-27: D170 to D177). **Its adversarial review found eight
ways to be WRONG** (T422 to T437, "What the review found" at the end,
answered by D178, the builder's defaults, which Stevan confirmed the same day). 17b and 17c are outlined here and
proposed in full when 17a is built.

**The census**: 124 probes wait for step 17. 104 stop at a method
call and 20 at `bless`, but **only 16 use `class`**: the rest call
methods of packages made with `bless`, `@ISA` or `our`, or run in
`eval`, all cut by D19 and D20, and will move to `by-design/`. Of the
16, perhaps 14 come through `SAME`; two (`class-feature-09`,
`pp-x249`) take a method's array for its count, which D18 faults, as
it does for a sub. As at step 15, the language gains far more than
the census shows.

##### The picture

**An object is a value that says which instance it is; an instance is
a block of the collector's that holds its class and one slot a
field.** A class is itself an instance of `Class` (D182), made as the
program starts from what the compiler wrote down: its name, its
parent, its fields, the code of each method, the code that builds an
instance. `Object`, `Role` and `Class` are the first three, built by
hand in the runtime; nothing in the language names them until the
metaobject protocol (step 28), so to a program they do not exist
(T415).

**The program is one file until step 18, so every class, every method
and every call is known as it compiles.** That is what lets the
compiler's walks (D18's shapes, D69, D76, D77, D109, D57, T230's
rule) see through a method call: a call `$x->m(...)` may reach any
method named `m`, and the walks take all of them (Q3). The runtime
dispatches by a number the compiler gives each method name: a class's
table, built as the program starts, holds the code for each number it
answers, its parent's where it has none of its own.

**Construction is generated code, as a sort's comparisons are**
(D83): `Name->new(LIST)` calls a C function written for the class,
which checks the pairs, makes the instance, runs every field's
initializer from the root class down, then every `ADJUST` from the
root down (T400), and gives the object back. The runtime still calls
no generated code: it makes the instance and fills the tables.

##### The language at 17a

- **`class NAME { DECLARATIONS }`**, at the top level, NAME a word or
  words joined by `::`, declared once (T409), not `Object`, `Role` or
  `Class` (T415), not the name of a sub (T407). A class may be used
  above its declaration (`17-used-before`): it exists before the
  program's first statement runs.
- **What the block holds is declarations, and nothing else** (Q2,
  T408): `field`, `method`, `my method`, `ADJUST`. No statement, no
  `my`, no `sub` (T411), no `use`, no class inside it.
- **`field $x`, `field @a`, `field %h`**, with a default (`= EXPR`)
  worked out at each construction, in order, seeing the fields above
  it and never `$self` (T401); a list for an array or a hash, an odd
  list for a hash a fault (`17-field-hash-odd`). A field is seen in
  the methods and `ADJUST` blocks of its own class, and not in a
  subclass (T56: a subclass may declare one of the same name,
  `17-shadow-field`).
- **`:param`** on a scalar field (`17-param-array`), `:param(NAME)`,
  with `=`, `//=` or `||=` for its default (`17-param-defined-or`),
  the default not worked out when the argument is given
  (`17-param-default-skipped`). A name used twice along the chain is
  refused, as perl refuses it (`17-param-collide`).
- **`:reader`**, `:reader(NAME)`: a method giving the field's value, a
  copy (`17-reader-copy`). **A reader of an array or a hash is
  list-shaped** (D18, T418): where one value is wanted it faults, where
  perl gives the count. **`:writer`** on a scalar field (Q5): `set_x`,
  one argument, giving the object back (`17-writer`).
- **`method NAME SIGNATURE BLOCK`** and `method NAME BLOCK` (D105: any
  number of arguments, worked out, none seen). `$self` is the object,
  **read-only** (T413). A method is a sub to every rule of step 8 and
  10a: copies, perl's order, a wrong count a fault (the language's
  message: perl's leaves `$self` out of its count, `17-method-count`),
  `return` and a last statement, list-shaped or not. Names may be
  perl's own words (`17-builtin-names`); not `new`, `isa`, `can`,
  `DOES`, `VERSION`, `DESTROY`, `AUTOLOAD`, `import` or `unimport`
  (T409, T416), not one already given by a `:reader` or `:writer`
  (T409). `method NAME;` with no block is refused (T419).
- **`my method NAME ...`** and **`$self->&NAME(ARGS)`**, a method seen
  only in its class's block (`17-lexical-method`).
- **`ADJUST BLOCK`**, any number, run in order after every field
  (T400); it sees `$self` and the class's fields; `return` leaves it.
- **`:isa(PARENT)`**, one parent, a class declared above (T410). A
  parent's methods are the child's unless it has its own, and its
  `:param`s are the child's arguments too (`17-param-parent`).
- **`NAME->new(PAIRS)`**, on a class's name and nothing else (Q4:
  perl takes an object too, `T411-new-on-object`). Each pair names a
  `:param` of the class or a parent; an odd count (T402), an unknown
  name, a missing required one (T404) or **a name given twice** (T403,
  D187: perl lets the last win, in silence) is a fault, each found
  before any of the construction runs (D178). Inside a method,
  **`__CLASS__->new(...)`** makes one of the object's own class
  (`17-field-class`).
- **`EXPR->NAME(ARGS)`** and `EXPR->NAME`, a method call: the
  invocant first, then the arguments, a variable invocant read when
  the call is made (D14, T405). **`$self->SUPER::NAME(...)`** in a
  method. A call whose invocant is undef, not an object, or an object
  with no such method is a fault (`17-undef`, `17-unblessed`,
  `17-missing`); **a name no class has is refused**, and so is
  `NAME->m` for a NAME no class has, and a method of a class called on
  its name (T411).
- **An object** is true, `==` and `!=` to another by identity, `ref`
  gives its class's name, `builtin::blessed` the same,
  `builtin::reftype` `OBJECT` (`17-object`); **anywhere a number or a
  string is wanted it is D112's fault** (T414), printing and hash keys
  among them. `die` throws one as itself and a `catch` gets it
  (`T414-caught`). **`EXPR isa NAME`**, NAME a class the program
  declares (T52 for its precedence; perl gives false for any other
  name, `17-isa`).
- **A field is a container** (T412): a loop over a field's array or
  hash freezes it (D17), as over any array; `\@a` of a field in a
  method is in (D110, `17-field-ref`), and what references reach knows
  it (D109).
- **Refused at 17a**: everything above marked so, and `class NAME;`
  without a block (Q5), `class NAME VERSION` and `:isa(NAME VERSION)`,
  a method chosen by a string, a class named by a string (`$c->new`,
  `ref($self)->new`), `next::method` (T417), `NAME::m($obj)` (T411),
  calls of `UNIVERSAL`'s methods (T416), `new NAME` (perl refuses it,
  `17-indirect`).

##### What perl does that the obvious build gets wrong

The rows of T400 to T421; the ones that would print what perl doesn't:

- **Construction is two passes** (T400): fields of every class, root
  first, then every `ADJUST`, root first. One class finished before
  the next prints in another order.
- **A variable invocant is read late** (T405): the obvious build reads
  `$o` before working out the arguments.
- **Which method runs, and whether it gives a list, is known only as
  the program runs** (T406): a shape decided by the method the
  compiler happens to see first is WRONG for the other.
- **A sub of the class's name is called instead of the class** (T407).
- **A class's block runs where it stands** (T408): a `my` in it is
  undef until then, for every method and default that reads it.
- **A loop over a field's array sees what the loop pushes** (T412).
- **An object made a string is its address** (T414), which differs
  from run to run.

##### The questions, each with a recommendation: all taken, D170 to D177

- **Q1 (D170). Three sub-steps, and the core from the first** (D185): 17a
  classes as perl 5.42 has them, on the core of D182 built from the
  start, its three names held back from programs; 17b roles, by the
  roles perl; 17c representations and the construction protocol.
  **Recommended.** Rejected: plain records for classes at 17a and the
  core at 17b (every class would be made twice over, and D182 says a
  class *is* an instance of `Class`).
- **Q2 (D171). A class's block holds declarations only** (T408, T411):
  `field`, `method`, `my method`, `ADJUST`. **Recommended.** Rejected:
  `my` in the block with perl's meaning (a variable that is undef
  until the block's place in the file is reached, T408: a file
  variable says the same, and every reader of it would need T147's
  rule again); `sub` in a class (perl calls it as a method with the
  class's name or an object first, T411: a second kind of method, and
  the first thing a class method wants is a class named by a string).
- **Q3 (D172). A method call reaches every method of its name**, the program
  being one file: its shape is a list if any of them gives one, and
  the fault of D18 is raised at run time by the method reached, as a
  `return` raises it now; every walk over names takes all of them.
  **Recommended.** Rejected: refusing a call whose methods disagree in
  shape (stricter, and refuses `v` in two unrelated classes); types
  to narrow it (step 25). What it costs: a method that changes a field
  makes every call of its name a change of that field's name, wherever
  the call is, which is blunt and safe; whether it bites is for the
  review and the census to say.
- **Q4 (D173). `new` on a class's name alone, `__CLASS__->new` in a method.**
  **Recommended.** Rejected: `$obj->new` as perl has it (T411), a
  class named by what a value holds.
- **Q5 (D174). The surface of 17a**: `:writer` in (it is small, and perl 5.42
  has it); `class NAME;` without a block, `class NAME VERSION` and
  `:isa(NAME VERSION)` out until a step wants them (the first is a
  class that runs to the end of the file or the next `package`, which
  is step 18's question). **Recommended.**
- **Q6 (D175). `$self` is read-only, and a field is a container** (T412,
  T413): frozen by a loop over it, reached by `\`, known to D109.
  **Recommended.**
- **Q7 (D176). An object is a reference by D112**: true, `==` by identity,
  `ref` and `blessed` its class, `reftype` `OBJECT`, a fault as a
  number or a string. **Recommended.** Rejected: a string for an
  object (perl's is an address).
- **Q8 (D177). `Object`, `Role` and `Class` are held back**: refused as a
  class's name and after `isa`, until step 28 shows them (T415).
  **Recommended.** Rejected: letting a program see them now (`$o isa
  Object` would be true here and false under perl).

##### 17b and 17c, in outline

**17b, roles**: built, on D332 to D337 (below, "17b, as built").

**17c, representations and the construction protocol** (D180):
built, on D338 to D341 (below, "17c, as built"). The options weighed for the referee were a translation to
blessed packages (taken, D338), a patch to the roles perl, and a model
of its own (D5); for the protocol, `p5-UNIVERSAL-Object`'s methods
(`REPR`, `CREATE`), left out until a program needs one (D340).

##### In the runtime and the compiler, 17a

- **The runtime** gains an object's tag and an instance's block (its
  class, then one slot a field, the collector walking them as it walks
  an array), a class's block (an instance of `Class`, its slots the
  name, the parent, the fields' count, the method table), the three of
  the core made by hand, and dispatch: `rt_method(ctx, obj, id)` gives
  the code or faults. A frozen field is a frozen container as now.
- **The compiler**: `class`, `field`, `method`, `ADJUST` in the
  parser and the table of names; the resolver gives each field its
  slot and each method name its number; the checker's walks learn
  method calls (Q3); the code generator writes a C function a method,
  `$self` its first parameter, and one a class's construction (T400),
  and the tables the runtime fills at the start.
- **Tests**: a model, `t/models/obj.py` (Python's classes with perl's
  two passes, readers, `SUPER`), writing `same` tests and the edges'
  faults; fault tests by hand at each edge; refusals from a table
  (`briefs/step17a-refusals.py`); C tests of dispatch and the
  collector's walk of an instance.

##### How it moves the other files

- **SURFACE.md**: the rows of "Classes" by the answers: `:writer` In
  (Q5), `sub` inside a class and `my` in a class's block Cut (Q2),
  `class Name;` Later (Q5), `$obj->new` Cut (Q4), `UNIVERSAL`'s
  methods Cut (T416).
- **DIFFERENCES.md**: rows for what a Perl programmer will meet and
  miss: `sub` in a class and class methods (`P->make(...)`), `my` in a
  class's block, `$obj->new` and `ref($self)->new`, `->isa` and
  `->can`, a reader of an array where one value is wanted. Each to be
  rated with the answers.
- **The census**: as above, about 16 in and 108 by design.

##### Where 17a meets step 14, as built

Written before closures landed, and read against "14, as built" since
(the claims `17-clo-*` are perl's, run 2026-11-27):

- **A sub with no name in a method, a field's default or an `ADJUST`
  captures a field as it captures a `my`** (D161). A scalar field is
  the instance's cell from construction (D178, T432), so the closure
  holds that cell: it sees a later store and stores through it, each
  instance its own (`17-clo-field-live`, `-field-store`,
  `-instances`); an array or a hash field is held by its block
  (`-array-field`). A field's default may make a closure over the
  fields above it, and an `ADJUST` too, both live (`-default`,
  `-adjust`).
- **`$self` is captured as a read-only `my`** (D175, D178): a closure
  that uses it, or a field, uses something from outside, so D161
  makes a new one each time; one that uses nothing is one value for
  the run (`-identity`).
- **The walks compose by union**: a method call reaches every method
  of its name (D172), and a call through a reference every sub with
  no name in the program (D163), those written in methods, defaults
  and `ADJUST`s among them. A store by such a sub to a field it
  captured is a change of that field, as `changedBy` counts a store to
  what a sub with no name captured; and `NAME->new` is a call of every
  default and `ADJUST` (D178), so of what they call, through a
  reference too.
- **`->&name`** is refused on main with a message naming step 17;
  17a takes in `$self->&name` below its `my method` alone (D178, T424).
  Outside a class `$p->&m` is a call of `main::m` to perl
  (`17-amp-outside`), and stays refused.
- **`my sub`** stays Later (D160); in a class's block D171 refuses it
  with everything else that is not a declaration.

##### What of perl's class we do not want (D179)

Stevan, 2026-11-27, after the review: perl's `class` is in places
badly designed, and Curly is to be stricter than it, not repeat it.
**D179** lists what is not wanted, from T400 to T437, and where each
stands: most are refused already, by D171, D173, D175 and D178. The
two it left open are answered by **D187** (Stevan, 2026-11-27): a
parameter given twice is a fault, found before any of the
construction runs, with the odd count, the unknown name and the
missing one (T403); and the construction order stays perl's two
passes for 17a (T400, T427, as D178 answers it), to be taken up again
at 17c with the construction protocol (D180). D170 to D178 stand as
they are, and 17a is built on them.

##### What the review found

A reader who did not write the proposal, given it, the decisions and
perl (`briefs/step17-review/FINDINGS.md`, 17 findings, 80 programs,
each a row of `briefs/claims17.py`), found **eight ways to be WRONG**
and nine lesser things: T422 to T437. Every one comes from one fact
the proposal left out: **a class is a package, and a method a sub of
it**, so names in a class are looked up there, and `new`, readers and
writers are code that runs. **D178** has the answers, the builder's
defaults for Stevan to confirm. They amend 17a as follows.

- **A call of the program's sub in a class** (T422, finding 1): perl
  looks a bare name up in the class's package and never in `main`, so
  `helper(1)` dies there. Refused, with a message naming `P::helper`;
  **`main::helper(1)` is taken in**, which perl runs. The same in a
  field's default and an `ADJUST`.
- **Names a method may not have** (T423, T425, finding 2, 4): the
  thirteen `use v5.42` imports (`true`, `false`, `weaken`, `unweaken`,
  `is_weak`, `blessed`, `refaddr`, `reftype`, `ceil`, `floor`,
  `is_tainted`, `trim`, `indexed`), the five special blocks, a class's
  name, and `N` in `C` when a class `C::N` exists. The same for a
  reader, a writer and a `my method`.
- **A class's name** (T426, finding 5): every part begins with a
  capital letter, and is not one of perl's own (`UNIVERSAL`, `CORE`,
  `SUPER`, `DB`, `STDIN` and the rest) nor a package perl holds by the
  end of the preamble with every pragma D16 allows, a list kept in
  `names.ts` from a run of perl. The C names made from a class's and a
  method's are injective and prefixed (finding 17).
- **`my method` and `->&`** (T424, finding 3): a `my method` takes
  every call of its name below it, a builtin's too, and `->&` calls
  with no dispatch. So: no `my method` of a perl word or an import;
  `->&NAME` only below `my method NAME`, only of one, only on
  `$self`; no `my method` beside a method of its name.
- **`new`'s order** (T427, finding 6): its keys are read at the call,
  and each value at its field's turn, after the defaults above it, the
  parents' included. **Agreed**: `new` is handed places, as a sub is
  (D73), and copies each value at its turn; D76's walk counts every
  default above a `:param`, along the chain, as a later part.
- **What `new`, readers and writers run** (T428, finding 7): the
  walks see `NAME->new` as a call of every field's default and every
  `ADJUST` of NAME and its parents, `__CLASS__->new` written in C as
  that for C and every class below it, a reader as a read of its field
  and a writer as a store.
- **The invocant** (T429, finding 8): the call's first argument, in
  every shape D14 knows, for D14 and every walk.
- **Names inside a class** (T430, finding 9): a field is seen from its
  declaration on, as a `my` is; `$self` is not a parameter, a `my` or
  a field, and no `my` or parameter takes a field's name.
- **`SUPER::`** (T431, finding 10): the parent of the class the method
  is written in, resolved as the program compiles; on `$self` alone;
  not `SUPER::new`; no other `->NAME::NAME`.
- **References** (T432, finding 11): `\$x` of a scalar field is the
  same cell each time, made with the instance; `\$self` is refused;
  `ref \$o` is `REF`. Every place the runtime asks "is this a
  reference" learns the object's tag, `rt_ref` first, and each has a
  test.
- **17b** (T433, finding 12): no `SUPER::` in a role, and T422's rule
  in a role's block too.
- **Attributes** (T434, finding 13): hard against their brackets, no
  blank inside them, never empty, each once.
- **When the constructor faults** (T435, finding 14): an odd count, an
  unknown name and a missing one are all found before any of the
  construction runs, which stops sooner than perl and is allowed.
- **D150** (T436, finding 15): a field's declaration is a statement.
- **The core** (finding 16): `Object` gives a program's classes no
  method to dispatch to; a test calls each name the core might have.
- **The tests** (T437, finding 17): no test asks perl for the
  segmentation fault of a `grep` whose method shifts the field it is
  over; a parent's `ADJUST` that dispatches to the child's method is a
  `same` test; findings 1 to 5 are refusals from the table, not the
  model; a reader of a hash field shows D27's order, so its test is a
  `new` test; construction runs under the stress knob with the
  instance in a slot; nested construction counts against D68's limit;
  `use experimental 'class'` stands with the pragmas, before the first
  statement.

#### 17a, as built, and its independent review

Built. The account ("17a, as built", and "What the independent review found (17a)") is in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md), under step 17.

#### 17b, as built

Built (D332 to D337). The proposal, its review, the mending of the roles perl and the account ("17b, as built") are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md), under step 17.

#### 17c, as built

Built (D338 to D341). The proposal, its review and the account ("17c, as built") are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md), under step 17.

### 18. Modules

Referee: perl. Size: large.

`package Name;` as the name of a file's subs, and nothing more (D19);
`use Name;` of the program's own files, found at compile time; a sub
of another package called as `Name::f($x)`. Decides: how files are
found; imports, if any (`Exporter` needs package variables, which are
cut); `package Name { }` as a block; `__PACKAGE__`; core modules
(`List::Util`, `Scalar::Util`, `POSIX`, `constant`). Crayon's four
modules are the worked example of what a port has to bend: `use
Exporter 'import'; our @EXPORT_OK`, and a trailing `1;`.

#### 18a: files, `use`, packages (built)

Built (D344 to D346). The proposal, its adversarial review (T861 to
T875), how it was to be built and the account ("18a, as built") are in
[`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md), under step 18.

#### 18d: imports (built 2026-12-02, D350)

**As built**: as proposed and as the review amended it, below. The parser
reads `:export` and a `use`'s list and gives a bare call its import's
whole name (`parser.ts`, `calls`); the resolver holds each listed name to
a sub its module marks; nothing else changed. Tests t/6920 to t/6955
(`briefs/step18d-tests.py`), their breakages (`briefs/step18d-mutations.py`), `examples/test-module.pl` with its `Test.pm`,
and the referee, `t/oracle/importer.pm`. The proposal:

Referee: perl 5.42 with `t/oracle/importer.pm` (`-Mimporter`), a
variation of grey-static's. **Size**: small. The parser takes `:export`
on a sub and a list on a `use`; the resolver gives a bare call the sub of
another file's package; the loader, the checker, the generator and the
runtime do not change. The core modules are not part of it and wait, as
D347 has them, with D350's note of what they will have to answer.

**The picture.**

```
lib/Test.pm                                 main.pl
  package Test;                               use v5.42;
  sub ok :export ($t, $name) { ... }          use Test qw(ok is);
  sub is :export ($g, $w, $name) { ... }      ok(1, "one");        # Test::ok
  sub helper ($x) { ... }      # not marked   Test::helper(3);     # as at 18a
```

A name in the list is the module's sub, from the `use` to the end of the
file, in every package and class block of it. Nothing is made in the
using package: the sub is not `main::ok`, not a method of a class that
calls it, and not seen by a file that uses this one. `use` stands only
at the top of a file (D344.2), so the scope of an import is its file and
there is no import of a block.

**What is in**, each run under perl 5.42 with the referee on 2026-12-02:

- `sub NAME :export SIGNATURE BLOCK`, in the package a module's file is
  named for; `:export` hard against its colon, as the class attributes.
- `use Name qw(a b);`, `use Name 'a';`, `use Name ('a', "b");`: `qw` or
  plain string literals. `use Name ();` is `use Name;`.
- The imported name called with parentheses, as any sub; `\&ok`; the
  call inside a `package` block, a class's method, an interpolation, a
  `map` block. `Test::ok(...)` still names it.
- A name imported twice, by one list or two of the same module: perl
  takes both, quietly under the referee, and so does the language.

**What is refused**, with what perl does:

| The program | perl 5.42, with the referee | Why refused |
|---|---|---|
| A name in the list that the module does not mark, or a module that marks nothing | the referee dies as it compiles; with no `:export` at all perl warns `Attempt to call undefined import method with arguments ("f") via package "Plain"` and runs | a list names exports |
| `use Test qw(ok);` and a `sub ok`, a class's `sub ok`, a `method ok` or a `my method ok` anywhere in the file (T881) | `Subroutine ok redefined`: it is a new body of the lexical in this file, there is no `main::ok`, and a bare `ok(...)` is then `Cannot invoke method "ok" on a non-instance` for a method. (A sub above the `use`, where the import would win silently, cannot be written: D344.2.) A `:reader` of the name, and a method of the name in a class of another file, are fine in perl and in | one meaning for a name in a file |
| The same name imported from two modules | the later one, silently | the same |
| `sub h :export($x) { }`, no blank before the signature | `Invalid CODE attribute: export($x)`: the signature is read as the attribute's argument | says to put a blank there |
| An exported `say`, `length`, `uc` | the import is called in place of perl's own | refused already: "a sub may not be called say" |
| `use Test @names;`, a list that is not literals | works, the list worked out as the program compiles | nothing runs as the program compiles |
| `Two.pm` holding `package Three; sub b :export` | `use Two qw(b)` does not reach it: `Two` has no `import` | `:export` in the file's own package |
| `:export` in the main file, on a `method`, on `sub { }` or `my sub`, in a class or a role, or in a package that has a class's name | varies; in a class the sub is a method too (`Opt->Some` runs) | D350.3 |
| A call of an import of a file this file uses, not listed here | `Undefined subroutine &main::ok called` as it runs | "the program has no sub called ok", as today |
| `Name->import(...)`, a sub named `import` | the referee's `import` is a sub of the package | cut already (D19, T860) |

**The tests**: golden tests `mod-import-*`, each a `same` test under the
referee or a `refused` one worked by hand; `t/checks.py` gives perl
`-Mimporter` for a test whose modules or main file say `:export` or
give a `use` a list, and a test of the check itself: the referee taken
away, a test goes red. `examples/`: a `Test` module and a program that
uses it. The ports stay one file each (D347).

**How it moves the documents**: `SURFACE.md`'s row for `use Module
qw(names)` splits, the program's own modules In, perl's own Later, and
`:export` gains a row; `DIFFERENCES.md`'s row for imports keeps perl's
own modules and `Exporter` and gains what an import here is not (a
package sub, a method, a default list); `LANGUAGE.md` gains imports. The
census does not move: no probe has a module of its own.

**What the review found** (2026-12-02; `briefs/step18d-review/`, T888 to
T890). Two programs that ran and differed, neither in the rules above:
a sub called `_` is `main::_` to perl whatever its package, which was
WRONG at 18a before any import (`Q::_(2)` ran where perl dies) and is
refused now, `_` among perl's own names; and the referee's `require B`
found a module of the program's called `B`, so the referee now loads
nothing as the program compiles. What the rules did not say and the
build does: a method of an import's name is refused as a sub is, in any
class of the file; an import named for a class is refused by 18a's rule
that no sub has a class's name (T890); `:export` in a module with no
package line is refused with the others not in the file's package; a
number after the module's name is refused however spelled (`1.0` is a
version to perl and `'1.0'` a name); a string of a list is its value,
escapes read; `main::ok(...)` after an import is refused, as perl dies
of it; and the scope is the whole file only because D344.2 puts `use`
above every declaration. The quiet of a name imported twice is the
referee's (`no warnings 'shadow'`): perl's own `export_lexically` warns
`"state" subroutine &ok masks earlier declaration in same scope`. Left
as limits: a test with `:repr` and an import has no referee (D338
translates one file), and a module called `Importer` on a file system
that folds case would be the referee's.

#### Packages as classes: `bless`, withdrawn (D343)

Proposed 2026-12-01 at Stevan's suggestion (`bless` of a reference made
on the spot, into a package whose subs are its methods, the class on the
block as at 17c) and withdrawn the next day for step 18c's bridge, where
old styles of Perl are translated rather than taken into the language,
which keeps D19's one object system (D343). The proposal, with T842 to
T846 and the survey of the census (`briefs/bless-survey/`), is in
[`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md), "Withdrawn: packages as classes".

### 18c. Curly modules used from Perl (D343)

Referee: perl, the module's own source run by it, and the program's
tests. Size: large. To be proposed after step 18, beside 18b.

**The aim** (Stevan, 2026-12-02): Perl programmers use Curly modules, and
a Perl codebase moves to Curly a class at a time, as Moose let a
codebase move to Moose, with only as much interoperation as that needs.
**A Curly module is already a Perl module** (D2): erased, it is perl
5.42's, and prints what perl prints. So it ships two ways, as source that
perl runs as it is, a pure-Perl version guaranteed to agree, and compiled,
loaded through a binding and used when it is there; one test suite holds
both. Of what the language has, a `class` as 5.42 has it runs under a
stock perl (experimental, which `use experimental 'class'` quiets); a
`:repr` class does once `tools/repr-referee/translate.pl` has written it
as blessed packages, so the referee is the fallback's generator; a role
needs the roles perl, or a flattening the translator does not do yet.

**The first slice**, to find the real problems before anything is fixed:

1. One Curly class, written by hand, compiled to a shared library with a
   C ABI and bound from Perl through FFI::Platypus (D329's test-time
   dependency): plain data in and out, numbers and strings (perl's UTF-8
   flag against D24's Unicode strings); a Curly object a handle, a blessed
   perl scalar holding a root the collector keeps (a table of roots in
   the context, D28), released by the handle's `DESTROY`; a fault turned
   into a `croak` at the boundary, the context then dead; Curly's output
   through PerlIO, or both flushed at each crossing; no Perl object or
   code reference into Curly, so no cycle through both collectors; Curly
   classes final from Perl's side, perl's `isa` and `can` answered by the
   glue.
2. A translator, in Perl with PPI, for a small subset of Moose and Moo
   (`has` with `is`, `required` and `default`; `extends` between
   translated classes; `BUILD`), whose output is Curly source a person
   keeps: what means nothing (`__PACKAGE__->meta->make_immutable`, `no
   Moose`, `1;`) dropped, what means something rewritten to its equal or
   the class refused and left in Perl (D2: erasing a construct that does
   something would be WRONG).
3. One small class of Stevan's Moose code, moved, its own tests passing
   against the compiled version: **the program's tests are the oracle**.

**Open, for the proposal**: XS or a C ABI with FFI (XS converts perl's
values richly but is built against one perl; a C ABI needs no compiler at
install and serves 18b's direction too, at the cost of marshalling deep
data); the runtime as a library (an entry point that is not `main`, the
class tables built once per interpreter); `BUILDARGS` and `new({...})`,
the hooks D340 left out until a program needs one; roles against D339(c);
type constraints before steps 25 and 26; Moose's error text.

### 18b. Foreign functions (D329)

Referee: perl with FFI::Platypus installed. Size: large, to be measured.

To be proposed once step 18 is built, and not before (Stevan,
2026-11-30). A C library's functions declared in a module and called
from the language; written for perl, the same declarations go through
FFI::Platypus, so that perl and the language run the same library and
print the same bits. The evidence and what is left to decide are in
`docs/briefs/ml-probe/README.md` ("Picking this up"). The first user in
mind is a Tensor library over ggml for machine learning, but the step is
for any C library. GPU runs are not checked (D329).

### 19, 20. Regexes

Referee: perl. Size: large, twice.

Matching, then substitution, `split`, `tr` and `qr`. The pattern is
compiled by the compiler into a program the runtime's matcher runs, a
backtracking matcher with perl's order of trying. Decides: the subset
(`SURFACE.md`); `$1` or only returned and named captures; a step limit
on backtracking, since a regex is the one place a small program can
run for ever by accident. Traps: T66, T67.

**Step 19 is built** (matching, with the step limit, D225 to D244). Its proposal, review and "as built" accounts are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md). **Step 20 (substitution, `split`, `tr`) is agreed** (2026-12-03, D351 to D361: Stevan took every recommendation below), cut in 20a, 20b and 20c, with `qr` and named captures left for a 20d, outlined there. **20a, `tr`, 20b, `split`, and 20c, `s///`, are built** ("20a, as built", "20b, as built" and "20c, as built", below); 20d is outlined.

#### 20, the proposal (2026-12-03)

**Agreed** the same day (Stevan: "I accept all your recommendations,
record them and build 20a"): Q1 to Q11 are D351 to D361, in order.

Drafted at Stevan's request after step 18d, and **reviewed
adversarially the same day** by two readers who did not write it, one on
`split` and `tr` and one on `s///` (`briefs/step20-review/`). What they
found amends the rules below where it stands, and "What the review
found", at the end, has the account (T910 to T938). Every statement here
about perl was run under 5.42.0 on 2026-12-03 and is a row of
`briefs/claims20.py`, which `claims.py` reads; the traps found writing
it are T891 to T909 (`TRAPS.md`, "Found proposing step 20"). Each
question has a recommendation and no answer yet: the decisions get
their numbers when Stevan gives them.

**What it is for.** It is the largest thing left between a Perl
programmer's text-handling code and the language. 156 of the census's
285 refused probes are refused first for it (77 at `s///`, 44 at `tr`,
28 at `split`, 7 at `qr`), and 19 of the 54 examples wrote helpers where
`split` would stand (`examples/BENDS.md`, "Not yet: split, regexes"). A
script that looks in those 156 for the other refusals it can see (a
loop's variable changed, `our`, `qr`, `/ee`, `$1` outside a replacement,
`AUTOLOAD`) finds none in 105. Some of the 105 test the order perl reads
a changed variable in, and D76 will refuse those (T905). That is a
script's guess; the account will count.

**The size.** The outline says large. The workbench's `MODELS.md` is not
in this checkout; by the reading earlier steps give it (13a, 16), a step
that touches every pass of the compiler and the runtime is large for
this model, and this one does: the lexer gains two quote-like operators,
the parser three nodes, the resolver `$1` in one place, the checker what
a place is and two new ways to change one, the generator a loop it
drives, and the runtime three functions over the matcher. Cut in three
(Q1), each part is medium or less.

##### The picture

```
          the matcher, as step 19 built it (runtime/regex.c)
             re_search(from, notempty): the next match from here
                                  |
       +--------------------------+---------------------------+
   m//g, a list                split                        s///
   rt_match_list (built)       rt_split: a list of          the generated code drives
   notempty: after an          fields; notempty: always     it: rt_subst_next, the
   empty match only            where a search starts        replacement worked out,
                               (T894)                       rt_subst_add; at the end
                                                            one store, if anything
                                                            was replaced (T900)

   tr///: no pattern, no matcher; two lists of characters made a table as
          the program compiles, and rt_trans walks the string once
```

**`split` and `s///g` walk a string as a list `/g` does.** `s///g`
replaces exactly the matches a list `/g` finds (T897). `split` differs
in one rule: a match of no length is never where a field begins, so each
search refuses an empty match where it starts and the matcher backtracks
for a longer one there (T894). The matcher has that rule already
(`notempty`, T544).

**`s///` is a loop the generated code drives**, since the runtime never
calls a block (D83). The runtime finds each match; the generated code
works the replacement out, `$1` to `$9` and `$&` being the match it is
on; the runtime keeps the pieces; at the end the generated code stores
the new string in the place, once, and only if something was replaced.
That is perl's order: the place keeps its old value while the
replacement runs, a sub the replacement calls sees the old value, and a
`die` out of the replacement leaves it as it was (T900). And since the
replacement is code either way, `/e` costs the parser and nothing more
(Q3).

**`tr` is not a regex.** Its two lists are known as the program compiles
and become a table, and nothing in them is interpolated (T902).

**What it leaves out**: `qr`, `\Q$x\E` in a pattern, named captures and
`%+`: the parts that make a pattern while the program runs, or need a new
kind of value (Q1).

##### The language at step 20

**Substitution.**

- **`PLACE =~ s/PATTERN/REPLACEMENT/FLAGS`**, or the pattern in brackets
  hard against the `s` and the replacement in brackets after it, blanks
  and newlines allowed between: `s{a}{b}`, `s{a} {b}`, `s(a)[b]`. No
  other delimiter (T901, and D227's reasons), and no `#` between the two
  parts, which perl takes for the replacement's delimiter when it is hard
  against the first (T937). The end of a bracketed part is found as perl
  finds it, by counting brackets in the raw text, quotes and comments
  unseen, and only then is the text read (T936).
- **The pattern** is step 19's: its subset and refusals, `/i` ASCII's
  (D230), the step limit (D232, D244), the matcher's memory under the cap
  (D243), and the empty pattern refused (T66). **The flags** are `g i m s
  x`, and `r` and `e`.
- **The place** (Q4) is a scalar variable, an element (by name, or
  through a chain of references), the scalar through a reference (`$$r`,
  `$r->$*`), or one of those assigned in brackets: `(my $t = $s) =~
  s/^\s+//;`, `($line = $raw) =~ s/#.*//;`. Its value is made a string as
  `=~` makes one now: undef, a reference and a whole Num from 10^15 fault
  there (D48, D112, D36). Its indexes and keys, and the calls in them,
  are worked out once, before the first match, and the store at the end
  goes to that element (T928). Under `/r` the left side is any one value,
  and nothing is changed.
- **The replacement** is a double-quoted string by the rules a string
  has (11a, D111, D256: variables, elements, slices, `\n`, `\U...\E`,
  `\u`), and in it **`$1` to `$9`, `${1}` to `${9}` and `$&`** are the
  groups of the match being replaced and the whole of it (Q2). A group
  that took no part is undef, and undef in a string faults (T898). `$N`
  past the pattern's groups, `$10` and up, `$0` and `${0}` (the
  program's name to perl, T932), and `\1` to `\9` (T933) are refused. So
  are `[`, `{`, `->[` and `->{` hard after `$1` to `$9` or `$&`, which perl
  reads as an element of its arrays `@1` and `%1` (T931, as T689 for `$!`):
  `\[` writes the text, and `${1}[` is the group and a bracket. A
  backslash before a bracket of the replacement's own delimiter is
  refused, as D131 refuses it in `qq` (T929). `$1` and its kin are
  read-only: anything that would change one is refused (T934).
- **`/e`** (Q3): the replacement is one expression, worked out where one
  value is wanted and made a string as `.` makes one, with `$1` and its
  kin in it as in a string. It may call subs, and may read the place,
  which still holds its old value (T900). It may not hold a match, a
  substitution, a `split` or a `tr` of its own (T899), nor change the
  place or what the place names, itself or through a sub it calls (D76,
  T900), nor make a sub, `sub { }`, which would read `$1` when it is
  called, from whatever match is current then (T926). In its text a
  backslash before the delimiter is taken off before the code is read,
  and every other kept (T930). `/ee` stays cut: it is a string `eval`
  (D20).
- **What it is worth**: the number of substitutions, an Int, or false
  (D47) when there were none; where a list is wanted, that one value in a
  list (T896). Under `/r` the new string when something matched, and
  when nothing did the left side's value as it is, a number still if it
  was one (T927). It is an expression, like an assignment (Q5): `if ($s
  =~ s/^-//) { ... }`, `my $n = ($s =~ s/,/;/g);`, `while ($s =~ s/  /
  /) { }`. Under `/r` it changes nothing, and as a statement alone it is
  refused, as any statement that only has a value is (T921). `!~` with
  `s///` is refused (T935), and so is `**` after one (T918, as T561).
- **`/g`**: every match, left to right, the ones a list `/g` finds
  (T897); one `s///g` is one operation for the step limit.
- **The store** is one, after the last match, only when something was
  replaced, and it is a store like any other: to an element of an array
  or a hash that a `foreach` is over, D80's fault (T906); to a loop's own
  variable or `$_`, refused (D17).

**`split`.**

- **`split /PATTERN/FLAGS, EXPR, LIMIT`** and **`split /PATTERN/FLAGS,
  EXPR`**, in brackets or without. `split /PATTERN/` splits `$_`, and
  `split` alone is `split ' ', $_`, where a `for`, a `map` or a `grep`
  gives `$_` (D330).
- **The pattern** is `/.../` or `m` and a bracket (D227), with step 19's
  subset and the flags `i m s x`. `//` splits between characters, and is
  not the last pattern to match as it would be after `=~`: perl's `split`
  reads it so. Or a string literal (Q6): **one space**, however written,
  is awk's way (T893); a string none of whose characters means anything
  in a pattern (`split ","`, `split "::"`, `split "\t"`) is that pattern.
  A string with one that does (`split "."`, `split "|"`, `split "\\."`)
  is refused: perl takes it for a pattern, so that `split "."` gives no
  fields at all (E24-split-dot).
- **The fields** are perl's: an empty first field when the string begins
  with a separator of some length, and none when the match there is of no
  length (T895); never a match of no length where a field begins (T894);
  each group's capture between two fields, undef for a group that took no
  part; and a pattern that is `^` and nothing more, however written
  (`/^/`, `/(?:^)/`, `^` with blanks and a comment under `/x`), matched as
  under `/m` (T892, T915).
- **The limit** is an Int (Q7). Above 0, at most that many fields, and
  trailing empty ones stay; below 0 they stay with no bound; at 0, or with
  none, **every trailing value that is the empty string or undef goes, a
  field's or a group's** (T895, T914). In awk's way the leading blanks go
  before the limit counts, and a string of blanks has no fields (T924). A
  limit that is not an Int is a fault, where perl takes `"2.7"` and `2.7`
  for 2 in silence (T908); a limit made of constants that is not a number
  written out (`1 - 1`, `-0`) is refused, perl folding it to 0 for the
  unseen limit below (T916).
- **The unseen limit**: when the right side of a list assignment is the
  `split` itself, in any brackets, and its left a list in brackets of
  scalars (variables, elements, `undef`) with no array, hash or slice
  among them, a `split` with no limit or a written `0` is given one more
  than the number of scalars, as perl gives it (T891), worked out as the
  program compiles. Anything else round the `split` (another item, a
  list slice, a hash slice on the left) gives none (T919).
- **What it is worth** where one value is wanted: how many values its
  list has, captures among them (T923), as `map` and `grep` are a count
  there (D84). But a `split` whose pattern has a capturing group is
  refused there: perl's count takes a group a quantifier gave back for one
  that holds something, and differs from its list (T912). As a statement
  alone it is refused, as any value is (T921).
- The string is made a string as `=~` makes one; the empty string gives
  no fields, whatever the limit.

**`tr`.**

- **`PLACE =~ tr/SEARCH/REPLACEMENT/FLAGS`**, and `y` the same, with
  `s///`'s delimiters. The flags are `c d s r`.
- **The lists**: characters; a range `a-z`, upward (T907); the escapes a
  double-quoted string has (D43), and a backslash before `-`, `\` or the
  delimiter; a `-` first or last is itself (T907), and only a `-` written
  as itself makes a range (`\x2d` is a character, T917). Nothing is
  interpolated: an unescaped `$` or `@` is refused (T902), and so is an
  escape perl does not know there (`\d`, T902), the case escapes `\U \L
  \u \l \Q \E \F` among them (T920), and a `-` hard after a range unless
  it is last (`tr/a-c-e//`, a death to perl, T920).
- **What it does** is perl's: each character of SEARCH becomes the one
  at its place in REPLACEMENT, the last repeated when the replacement is
  shorter; an empty replacement is the search list again, but under
  `/d`, where it deletes every character of SEARCH (T922); a character
  given twice takes its first place; `/d` deletes those past the
  replacement's end; `/s` makes a run of one character that came out of
  the table one character, a character `/d` deleted not ending the run
  (T925); `/c` is every character not in SEARCH (T903, T907).
- **Refused**: a replacement longer than the search list, and `/d` with
  a written replacement exactly as long (perl warns of each, T907, T922);
  under `/c`, a replacement of more than one character, and with `/d` one
  of any length (T903, T913, Q8); a table that makes a character below
  U+0100 one past U+00FF, without `/c`, where perl 5.42 answers by how it
  holds the string when the crossing comes by the replacement's last
  repeated or under `/s` (T910): refused whichever way it comes, one rule
  blunter than the bug, as D239 was for T569; and a replacement that is not empty and maps
  every character to itself (`tr/0-9/0-9/`: write `tr/0-9//`, T911).
- **What it is worth**: how many characters it found, an Int, 0 when
  none, not false as `s///` is (T896). Under `/r`, the new string, a
  string even when nothing changed (T911); alone as a statement, refused
  (T921). `!~` with `tr` is refused, and `**` after one (T935, T918).
- **The place** is `s///`'s, but for a count, `tr` with an empty
  replacement and neither `/d` nor `/s`, which changes nothing and reads
  any value (T904): `my $commas = ($line =~ tr/,//);`. **Every other
  `tr` stores its string whenever the string is not empty, whether or not
  a character changed**, as perl makes the place a string (T911): so a
  number becomes the string it prints as, and on an element of an array a
  `foreach` is over it is D80's fault even when nothing changed.

**`$_`.** `s/a/b/` and `tr/a//` alone are of `$_` (D330), and `$_` is
read-only (D17), as a loop's own variable is. So only `/r` and a count
stand there: `@lines = map { s/^\s+//r } @lines;`. `s/^\s+// for
@lines;` is refused, as `$_ *= 2 for @a;` is (Q10).

##### What is refused, and what faults

Refused, each with a message that names it:

| The program | perl 5.42 | Why |
|---|---|---|
| `s'a'$x'`, `s\|a\|b\|`, `s#a#b#`, `tr#a#b#`, `s{a}/b/` | each its own rules; between single quotes nothing is interpolated (T901) | D227's: `/` and the brackets |
| `$s =~ s//x/` | the last pattern that matched (T66) | D227 |
| `"abc" =~ s/a/b/`, `f() =~ s/a/b/`, `($s =~ s/a/b/) =~ s/b/c/` | `Can't modify constant item`, `Can't modify substitution` | not a place (Q4); `/r` says it |
| `substr($s, 0, 1) =~ s/a/b/` | changes `$s` | D254 |
| `$1` to `$9` and `$&` anywhere but a replacement; `` $` ``, `$'`, `$+`, `%+` anywhere | T554 | D228, Q2 |
| `$2` with one group, `$10`, `\1`, in a replacement | undef with a warning; `\1 better written as $1` (T898) | Q2 |
| A match, `s///`, `split` or `tr` in an `/e` replacement; `;` or `my` in one; `/ee` | `$1` changed for the rest of it (T899); several statements, a warning only of one before the last that does nothing (20-e-statements, 20-e-statements-silent); a string `eval` | Q3, D20 |
| `sub { }` in an `/e` replacement | the sub reads `$1` when called, from the match current then (T926) | Q2, Q3 |
| `$0`, `${0}`, `\1` to `\9`, `$1[0]`, `$1{k}`, `$&[0]`, a backslash before a bracket of the replacement's own delimiter, a change of `$1`, in a replacement | the program's name (T932); the group, with a warning (T933); elements of `@1`, `%1` and `@&` (T931); the element `$h{k}` for `$h\{k\}` (T929); `Modification of a read-only value attempted` (T934) | Q2 |
| A `#` between the two parts of an `s` or a `tr` | the replacement's delimiter when hard against the first part (T937) | |
| `$s !~ s/a/b/`, `$s !~ tr/a/b/`, with `/r` or without; `**` after `s///` or `tr` | the change made and its count turned round; with `/r`, does not compile (T935); `**` binds tighter (T918) | T561's reason |
| `$s =~ s/a/b/r;`, `$s =~ tr/a/b/r;`, `split /,/, $s;` as statements | `Useless use of ... in void context` (T921) | a statement that only has a value |
| An `/e` replacement that can change the place or what it names; a later part of an expression that changes what an earlier part names, `say $x, ($x =~ s/a/b/);` | `qaa` (T900); `b1` (T905) | D76 |
| `s///` or a changing `tr` on `$_` or a loop's own variable | changes the element | D17, Q10 |
| `/g` on `split`'s pattern; `split /,/, $s, 2, 3` | `Use of /g modifier is meaningless in split`; does not compile | |
| A `split` whose pattern has a capturing group, where one value is wanted | a count that differs from the list (T912) | Q9 |
| A `split` limit made of constants that is not a number written out, `1 - 1`, `-0` | folded to 0, and the unseen limit given (T916) | Q7 |
| `split "."`, `split "\\."`, a string literal with any character a pattern reads; `split $sep, $s` | a pattern (E24-split-dot) | Q6, D229 |
| `tr/$x/y/`, `tr/@a/b/`, `tr/\d//` | `$` and `x` are characters; `\d` is `d`, with a warning (T902) | Q8 |
| `tr/z-a//`; `tr/a/xyz/`; `tr/a-c/A-C/d`; `tr/a-z/XY/c` | dies; warns; warns; maps by places in the complement (T903, T907) | Q8 |
| `tr/a-z/_/cd`; `tr/\Ua//`; `tr/a-c-e//` | only U+0000 becomes `_` (T913); a warning (T920); a death (T920) | Q8 |
| `tr/\x{2022}\x{e9}/\x{100}/`, `tr/ab/x\x{100}/s`, and any `tr` without `/c` whose table makes a character below U+0100 one past U+00FF | two answers, by how perl holds the string, for a crossing by the replacement's last repeated or under `/s` (T910); a plain `tr/\x{e9}/\x{100}/` is answered one way, and refused with the rest | D24; one rule, blunter than the bug, as D239 was for T569 |
| `tr/0-9/0-9/`, a written replacement that maps every character to itself | never stores, where any other `tr` stores its string (T911) | Q8: write `tr/0-9//` |
| `qr//`, `\Q$x\E` in a pattern, `(?<name>...)` | | 20d (Q1) |

Faults:

- **A group that took no part, read in a replacement** (T898): undef
  where a string is wanted, as everywhere.
- **`split`'s limit not an Int** (T908).
- **A replacement made in an element of an array or a hash that a
  `foreach` is over** (D80, T906): perl's loop variable would show it.
  For a `tr` that is not a count, whether or not a character changed
  (T911).
- What a value made a string faults with already, on the left of `=~`,
  as `split`'s string and as an `/e` replacement's value: undef, a
  reference, a whole Num from 10^15. `/i` on a string with a character
  past ASCII (D230). The step limit (D244), one `s///g` or one `split`
  being one operation.

##### What perl does that the obvious build gets wrong

Each with its program and perl's output in `TRAPS.md`:

| | | |
|---|---|---|
| T891 | `my ($a, $b, $c) = split /,/, "a,b,,,";` | `$c` is `""`: an unseen limit of 4 keeps the trailing empty fields |
| T892 | `split /^/, "a\nb"`; `split /^a/` | `/^/` is `/^/m`, and nothing else is |
| T893 | `split ' '`, `split "\x20"`; `split / /` | awk's way for a string of one space, not for the pattern |
| T894 | `split /\|a/, "xaby"` | `("x", "", "b", "y")`: no empty match where a field begins, which is not `/g`'s rule |
| T895 | `split /(,)(x)?/, "a,b,"` | the trailing undef goes with the trailing empty field |
| T896 | an `s///` that replaces nothing; `tr/x//` | false; `0` |
| T897 | `"baaac" =~ s/a*/x/g` | `xbxxcx`: `/g`'s matches |
| T898 | `s/(a)(x)?b/[$2]/`; `s/(a)/$10/` | undef, with a warning |
| T899 | `s/(a)/ "x" =~ s{(x)}{y}r . $1 /e` | `$1` is `x` by the end |
| T900 | `$s =~ s/a/$s/g` on `"aaa"`; a `die` in `/ge` | the old value throughout; the place unchanged |
| T901 | `s'a'$x'` | `$x` as written |
| T902 | `tr/$x/QX/` | `$` and `x` |
| T903 | `tr/a-z/XY/c` | `Y` for every character but U+0000 |
| T904 | `tr/a//s` | changes the string, the replacement empty |
| T905 | `say $x, ($x =~ s/a/b/);` | `b1` |
| T906 | `for my $v (@a) { $a[0] =~ s/x/y/; say $v }` | `y` |
| T907 | `tr/abc/c/`; `tr/a-cb/xyzw/` | `ccc`; `xyz` |
| T908 | `split /,/, $s, "2.7"` | a limit of 2, in silence |
| T909 | `my $r = qr/(a)\1/; "bab" =~ /(b)$r/` | true: a `qr` goes in as text, its `\1` the outer `(b)` (for 20d) |

And T910 to T938, found by the review: "What the review found", below.

##### The questions, each with its recommendation

- **(D351)** **Q1, the cut.** Three sub-steps, each green and committed: **20a
  `tr`**, which needs no matcher and settles the place and the store;
  **20b `split`**, on the matcher; **20c `s///`**, the generated loop,
  `$1` in the replacement, and `/e`. **And a 20d, outlined, not
  proposed**: `qr`, `\Q$x\E`, named captures and `%+`, which make a
  pattern while the program runs or need a new kind of value. A `qr` put
  into another pattern is the matcher running one program inside
  another, with its groups renumbered and its backreferences meaning
  what they would as text (T909), and a `qr` is a value that prints
  `(?^u:abc)` and whose `ref` is `Regexp`. Of the 11 census probes that
  use `qr`, 9 wait for something else refused too (possessive and atomic
  groups, `(?^i:...)`, `(?{ })`, `/ee`, `@_`); 2 would move with `qr`
  alone, one printing a `qr` and one matching with it. Rejected:
  step 20 whole (too large to review at once, as D225 found of 19); `qr`
  now (machinery for two probes).
- **(D352)** **Q2, captures in the replacement** (the other half of DESIGN's open
  item 11): `$1` to `$9`, `${1}` to `${9}` and `$&`, in an `s///`
  replacement only, being the match replaced; a group past the
  pattern's refused, one that took no part a fault. D228 stands
  everywhere else. It is sound because a replacement runs once a match
  and perl's `$1` there is always that match's (T898), **but for a sub
  made inside the replacement**, which reads `$1` when it is called, from
  whatever match is current then (T926, found by the review: the first
  draft said this could not be seen). So no `sub { }` in an `/e`, and with
  that, what D228 feared, `$1` outliving its block and a failed match
  keeping the last one's, cannot be seen from inside one. `$1` and its
  kin are read-only (T934), `$0` is refused (T932), and a subscript after
  one is refused (T931). Rejected: no captures in a replacement
  (half the `s///` in the census and the examples use one); named
  captures only, `$+{name}` (nobody writes Perl that way, and it needs
  `(?<name>...)`, which is 20d's); `` $` `` and `$'` (as cheap as `$&`,
  one probe uses them, to be added when a program asks); `$1` after the
  match (T554 has not moved).
- **(D353)** **Q3, `/e`**: in, as one expression with Q2's names, no match of its
  own and no change to the place. **This moves `SURFACE.md`'s row for
  `s///e` from Cut to In**, a row with no decision behind it: the cut
  came before the replacement was code anyway. `/ee` stays cut (D20).
  Rejected: cut (`s/(\d+)/$1 * 2/ge` and `s{(\w+)}{$names{$1} // $1}ge`
  would be loops of `index` and `substr`, and 8 census probes use `/e`);
  a block of statements (perl warns of a statement before the last that
  does nothing, 20-e-statements, and is silent of one that does, so the
  refusal is a choice; `my` would be a declaration inside an expression).
  Its text is read as perl reads it: the end of a bracketed part found by
  counting brackets in the raw text (T936), the backslash before the
  delimiter taken off (T930).
- **(D354)** **Q4, what a place is**: a scalar variable, an element by name or
  through references, the scalar through a reference, or one of those
  assigned in brackets. Rejected: a scalar variable alone, as `chomp` has
  it (D130), since `$h{$k} =~ s/...//` and `$row->[0] =~ tr/a-z/A-Z/` are
  everywhere; `substr` (D254); a list (that is a loop).
- **(D355)** **Q5, an expression, not a statement**: `s///` and a changing `tr` have
  values and stand where a value does, and the checker counts each as a
  change of its place as it counts an assignment (D69, D76), so what perl
  would read late is refused (T905) and the rest agrees. A value nothing
  takes, `s///r` or `tr///r` alone, is refused as any value is (T921), and
  `!~` with either is refused (T935: perl makes the change and turns its
  count round, or does not compile under `/r`). Rejected: a
  statement of its own, as `chomp` is (D130): it would lose `if ($s =~
  s/^-//)`, `while ($s =~ s/  / /)` and `my $n = ($s =~ s/,/;/g)`, the
  commonest uses of the value, to save machinery that exists already.
- **(D356)** **Q6, a string as `split`'s pattern**: a literal of one space for awk's
  way, and a literal with no character a pattern reads for the pattern of
  those characters; any other string refused. Rejected: `/.../` alone
  (`split ","` and `split "\t"` are common and mean what they say); every
  string, as perl (`split "."` and `split "|"` are E24-split-dot's trap); a
  string in a variable (D229).
- **(D357)** **Q7, `split`'s limit**: an Int, a fault otherwise; the unseen limit
  of a list assignment taken as perl has it (T891), for the `split`
  itself and nothing round it (T919); a limit of constants that is not a
  number written out refused, since perl folds it to 0 (T916). Rejected: perl's
  truncation of a Num or a numeric string (one more rule, for limits
  nobody writes); refusing a list assignment from a `split` with no limit
  (it is the commonest line there is: `my ($k, $v) = split /=/, $pair;`).
- **(D358)** **Q8, `tr`'s lists**: no unescaped `$` or `@`, ranges upward, under
  `/c` a replacement of at most one character and with `/d` none
  (T913), a table that crosses U+0100 without `/c` refused (T910), a
  written replacement that maps every character to itself refused so that
  every other `tr` can always store (T911), and perl's warnings refused,
  the case escapes and `a-c-e` among them (T920). Rejected: perl's whole `/c` table (each character mapped by
  its place in the complement of the search list, T903, which nobody
  means); `$` and `@` as characters (perl's meaning, and safe, but a
  reader takes `tr/$a/$b/` for an interpolation).
- **(D359)** **Q9, values where one is wanted**: perl's, each: `s///` the count or
  false, `tr` the count, `split` how many values its list has, captures
  among them (T923; D84's choice for `map` and `grep`, made again). But a
  `split` whose pattern captures is refused there, perl's count differing
  from its list when a quantifier gives a group back (T912, a bug of perl
  5.42's). Rejected: refusing every `split` where one value is wanted (the
  count of fields is common, and right when nothing is captured).
- **(D360)** **Q10, `$_` and a loop's variable stay read-only** (D17): `s///` on them
  refused, with a message that says `/r` and `map`. `DIFFERENCES.md`
  calls this "the largest open question for the feel"; the
  recommendation answers it by leaving D17 as it is. Rejected: a loop
  variable writable by `s///` alone (the loop walks copies, D77 and D80,
  so the change could not reach the array: a new meaning, and a proposal
  of its own if ever).
- **(D361)** **Q11, the refusal of `1 while COND;`** (T938, found by the review, and
  not step 20's own): the compiler refuses it, and a lone `"x" =~ /x/;`,
  with "this statement only has a value ... perl warns that it is
  useless", and perl warns of neither: it is silent of the constants 0 and
  1 and of a match alone. With `s///`, `1 while $n =~ s/^(\d+)(\d{3})/$1,$2/;`
  is the commify idiom. Recommendation: keep the refusal, with words that
  are true ("nothing is done with it; write `while (COND) { }`"), mended
  in 20c. Rejected: taking `1 while COND;` (one more shape of statement,
  for a spelling `while (COND) { }` says as well); leaving the words.

##### What has nothing to choose

The order of matches is `/g`'s (T897), the replacement is a string as a
string is (11a), the matcher and its limits are step 19's, and what a
field is, is perl's to the letter (T891 to T895). `tr` on a string past
ASCII goes character by character, as every string here does (D24), and
has no `/i` (perl does not compile `tr///i`).

##### Tests

Each trap a golden test. A model for each operator, built on step 19's
`t/models/rematch.py` (a backtracking matcher of its own, in Python),
writing programs and their expected output: `t/models/split.py` (fields,
limits, captures, the unseen limit), `t/models/subst.py` (`/g` over empty
matches, `$1` in the replacement, the value), `t/models/trans.py`
(ranges, `c d s r`, the count); the oracle holds perl to each. Fault
tests at each edge: a group that took no part, the limit, a frozen array,
undef and a reference on the left, `/i` past ASCII, the step limit
across one `s///g`. Refusals from a table by hand
(`briefs/step20-refusals.py`), and the breakages
(`briefs/step20-mutations.py`). Beyond the tests, step 19's generator
(`briefs/step19-review/differential.py`) widened to `split` and `s///`:
random patterns and subjects, compiled and under perl. And the census
run again. The review's models are where the step's models start: each
models the proposal as amended and holds perl to it
(`briefs/step20-review/st-models/split_model.py` and `tr_model.py`,
`ss-model/subst_model.py`); each of T910 to T938 is a test.

##### How it moves the other files

- **`SURFACE.md`**: `s///`, `s///g`, `s///r`, `tr///` and `split` stay
  In, with their sub-steps; `s///e` from Cut to In (Q3), `/ee` Cut; `qr`
  and named captures from 20 to 20d; the row of `$1` gains "and in a
  replacement" (Q2); new rows for `s` and `tr`'s delimiters (Cut), a
  string as `split`'s pattern (Q6) and `tr`'s lists (Q8).
- **`LANGUAGE.md`** gains "Substitution", "split" and "tr", under strings.
- **`DIFFERENCES.md`**: the row of `$1` changes (in a replacement, not
  after a match); the row of a loop's variable keeps `s///` (D17); new
  rows, each a guess at Met: a string with a pattern's character as
  `split`'s pattern (habit, rarely); other delimiters for `s` and `tr`
  (habit, rarely); `tr`'s `/c` with a longer replacement, and `$` in a
  list (accident, rarely); a limit that is not an Int (accident, rarely);
  an `/e` of one expression (habit, rarely); and from the review, each a
  guess, a `split` with captures counted where one value is wanted, a
  `tr` across U+0100, `!~` with `s///`, a subscript after `$1` in a
  replacement (accident, rarely each). The paragraph "Regexes
  (steps 19, 20)" under "Decided, not built" loses its "No `s///e`" and
  its open question.
- **`DESIGN.md`**: open item 11 settled for the replacement; named
  captures to 20d.
- **`examples/`**: the helpers that stand in for `split` (`chars`,
  `words`, `lines`) can go, and `BENDS.md`'s section on them; the step's
  account will say which were changed.
- **The census**: about a hundred of the 156 move, by the script's
  guess; the account will count, and say how many D76 refuses.

##### What the review found (2026-12-03)

Two readers who did not write the proposal, given it, the decisions it
leans on and perl 5.42, each asked for a program the rules accept that
would run, not fault, and print what perl does not: one on `split` and
`tr` (`briefs/step20-review/FINDINGS-split-tr.md`, programs and models in
`st-*`), one on `s///` (`FINDINGS-subst.md`, `ss-*`). Neither could write
its findings file, the harness refusing a sub-agent a report; the
proposer saved each from its report unchanged and ran every finding's
program again under perl before taking it. Every finding stood. They are
T910 to T938, each a row of `briefs/claims20.py`, and the rules above are
amended where each says.

**Programs the rules as first written would have printed wrong**:

- `tr` on a place that holds a number (T911): perl makes it a string
  whenever the `tr` is not its identical one, changed or not, and an
  identical one never touches it. The draft's "the place is `s///`'s,
  stored only when something changed" printed `1` for `1/3 =~ tr/z/y/`
  times 3, where perl prints `0.999999999999999`. Now every `tr` that is
  not a count stores, and the one shape that would have to store and must
  not, a written replacement mapping every character to itself, is
  refused.
- `s///r` that finds nothing gives the left side's value as it is, a
  number still (T927); the draft said a new string.
- A sub made in an `/e` replacement reads `$1` when it is called (T926),
  so Q2's argument that `$1` could not outlive a replacement was wrong;
  `sub { }` there is refused.
- The place's index worked out again at the store (T928), a backslash
  before the replacement's bracket (T929, as T278), the backslash before
  the delimiter in an `/e` (T930), `$1[0]` and `$1{k}` (T931), `$0`
  (T932), `\2` (T933), a change of `$1` (T934), a `#` between the parts
  (T937): each a program the words left room for, and each now said.
- `split`: the count counts captures (T923); trailing empty captures go
  as empty fields do (T914); "`^` alone" is decided on the parsed pattern
  (T915); the unseen limit is the `split`'s alone (T919) and a folded
  limit is refused (T916); awk's way drops blanks before the limit counts
  (T924).
- `tr`: `/c` with `/d` and a replacement maps only U+0000 (T913), refused;
  a `-` made by an escape is no range (T917); an empty replacement under
  `/d` deletes (T922); a character `/d` deleted does not end a `/s` run
  (T925).
- `**` after `tr` or `s` (T918), which step 19 refused after a pattern
  (T561) and the draft did not carry over.

**Two bugs of perl 5.42's**, where the language cannot agree, and
refuses: a `tr` without `/c` whose table makes a character below U+0100
one past U+00FF answers by how perl holds the string, one way writing over
the next character (T910, two bugs of `doop.c`); and a `split` whose
pattern has a capturing group under a quantifier counts, where one value
is wanted, a group the quantifier gave back (T912).

**What perl warns of or dies at, and the draft took**: the case escapes
and `a-c-e` in a `tr` list (T920), a value nothing takes (`s///r;`,
`tr///r;`, `split ...;`, T921), `!~` with `s///` or `tr` (T935), the end of
an `/e` found by reading it as code (T936).

**And one that is not step 20's** (T938): the compiler's refusal of `1
while COND;` and of a lone match says perl warns that the statement is
useless, and perl does not. Q11 has it.

**What stood**, by the reviewers' models, each the proposal's words read
as perl reads them and held to perl, each made to fail first: `s///g`
replaces the matches a list `/g` finds, with `$1` and `$&` the match
replaced and undef for a group that took no part, and its value is
perl's (`ss-model/subst_model.py`: 20,000 patterns, 382,468 lines, no
difference); `split`'s fields, limits, captures and the unseen limit,
with the empty-match rule of T894 (`st-models/split_model.py`: 37,970
cases, no difference but T912); `tr`'s table (`tr_model.py`: 22,000 cases,
none but T910). perl held against itself, bytes against upgraded, found
nothing else: 62,000 cases.

#### 20a, as built (2026-12-03)

**Built** the same day as its decisions (D351 to D361; D362 has what the
build chose where they left room). The step's Size, by its own reading:
every pass touched, each lightly, and medium as the proposal had it.

- **What is in**: `tr/SEARCH/REPLACEMENT/FLAGS` and `y`, with `/` or two
  bracketed parts (blanks and new lines between, no `#`); the flags `c d
  s r`; the lists' characters, ranges, a string's escapes for characters,
  and a backslash before any other punctuation; the count, an Int; `/r`'s
  new string, always a string; a change of a place (a scalar variable,
  an element by name or through references, the scalar through a
  reference, a bracketed assignment to one, D354, D362), worked out once,
  stored always (T911, T928); a count or a copy of any one value; `tr`
  alone of `$_`, which is read-only (D360), so only a count and `/r`
  stand there. Every refusal of D355 and D358.
- **How**: the lexer reads `tr` and `y` into a token that holds both lists
  as written, a part's end found by perl's rule (T936); `compiler/src/
  trans.ts` reads the lists, refuses what D358 refuses where it stands,
  and makes the table, ranges of characters sorted and apart, each to
  itself, to a range, to one character, or deleted, a character given
  twice its first place (T907), and for `/c` the ranges the table does
  not take. The parser gives a `trans` node, which the checker counts as
  `++` of its place for D69, D76 and D17 (D355) and the generator makes
  as `++` of a place is made: the place worked out once, the value read,
  counted, made anew and stored. `runtime/trans.c` is two functions, the
  count and the new string, each a walk of the string with a lookup by
  halving; the new string is measured, then made once.
- **Tests**: t/8800 to t/8816, `same`, and t/8817 to t/8822, faults, from
  `briefs/step20a-tests.py`; t/8840 to t/8886, refusals, from
  `briefs/step20a-refusals.py`; t/8890 to t/8893 from `t/models/trans.py`,
  a table of its own by the definition, 480 cases drawn over lists,
  ranges, the flags, copies and characters past ASCII, which perl was held
  to before the compiler was; t/5467, step 19's refusal of `tr`, now a
  `same` test. The lexer's unit tests read the token. Broken on purpose
  (`briefs/step20a-mutations.py`): 41 ways, in the lexer, the tr compiler,
  the parser, the checker, the generator and the runtime, each caught.
- **The census**, run again: of the 156 probes that waited for step 20,
  the 40 that met `tr` first moved: 25 SAME, 1 LOUD (a sub that changes
  an element of the array its caller's `foreach` is over, D80), and 14
  refused by other decisions (6 `our`, 3 a loop's variable changed, D360,
  1 `@_`, 2 D76, 1 D57, 1 a `tr///r` alone after an assignment, D362). In
  all **1,667 SAME, 198 LOUD, 259 REFUSED, 4 UNJUDGED, no WRONG**. That
  one probe found that the words of D361's refusal claimed perl warns of
  `(my $w = $s) =~ tr/a/x/r;`, and perl is silent: the words now say so
  (D362, t/8854, a row of `claims20.py`).
- **Left for 20b and 20c**: `split` and `s///`, agreed (D352 to D357,
  D359); D361's words for `1 while COND;` come with 20c.

#### 20b, as built (2026-12-03)

**Built** the same day as 20a (D356, D357, D359; D363 has what the build
chose where they left room). Medium, as the proposal had it: the parser
gained one builtin, the regex compiler two things for split, the runtime
one file over the matcher.

- **What is in**: `split` with a pattern written out (step 19's subset,
  the flags `i m s x`), a string of one space for awk's way, or a string
  of characters no pattern reads; `//` between characters; `^` alone as
  `/^/m`, however written (T915); a third argument, the limit, an Int;
  the unseen limit of a split that is the whole right side of a list
  assignment to scalars, through any brackets (T891, T919); where one
  value is wanted, how many values, and a sub that gives a split back
  giving a list (D363); `split /.../` of `$_`, and `split` alone awk's
  way of `$_` (D330). Every refusal of D356, D357 and D359, and T939's.
- **How**: the parser reads `split`'s pattern itself (the list reader
  would take `/,/` for a match of `$_`), then up to two items; a string
  pattern is compiled character for character; `compileRegex` takes a
  `split` flag, which allows the empty pattern and makes `^` alone `^`
  under `/m`. A list assignment from a split gives it its unseen limit
  in the parser. `shapes.ts` has a split as a list in a list and not
  list-shaped (D359), and a sub that gives one back as a list sub.
  `runtime/split.c` is perl's walk on step 19's matcher: from where a
  field begins, the next match that ends past it (`notempty`, the
  field's start, every time: T894), what each group captured, the field
  after the last match kept or the trailing empty values taken away;
  awk's way skips perl's `\s` first. One split is one operation for the
  step limit, its offsets counted against the cap.
- **Found building it**: a WRONG of the build's own, `my ($p, $q, $r) =
  (split /,/, "a,b,,,");` leaving `$r` undef where perl has `""`, the
  brackets making a list of one (mended: the unseen limit looks through
  them; T919's row had the shape); a sub giving back a split stopped
  with an internal error, the resolver taking it for a sub of one value
  (mended, D363); and T939, `split "," . "", $s`, which the parser read
  as a pattern of `","` splitting `$_` (refused).
- **Tests**: t/8900 to t/8913 and t/8921, `same`, and t/8914 to t/8920,
  faults, from `briefs/step20b-tests.py`; t/8940 to t/8961, refusals, from
  `briefs/step20b-refusals.py`; t/8990 to t/8992 from `t/models/split.py`,
  split's walk written by the definition over step 19's model of the
  matcher, 480 cases of patterns, limits, counts, the unseen limit,
  awk's way, strings, `^` alone and `//`, which perl was held to before
  the compiler was (the model's own two mistakes were found that way).
  Broken on purpose (`briefs/step20b-mutations.py`): 30 ways, in the
  regex compiler, the parser, the checker, `shapes.ts`, the generator and
  the runtime. Two were not caught at first: an unseen limit given in
  place of a written one changed nothing, the generator preferring the
  written limit too (now the parser alone decides it, and the breakage is
  caught); and what the matcher remembers having tried, and failed, at
  the byte the last match ended (D240), kept into the next search, which
  begins there under another rule of what may be empty: an argument that
  a match from where a field begins cannot end there said keeping it
  could change nothing, and 3,000 generated splits showed it changes 11,
  each with a lazy quantifier. `split.c` forgets it; t/8921 holds four
  of the 11 and two written by hand, from perl. All 30 caught after.
- **The census**: of the probes that waited for step 20, the 29 that met `split` first moved: 19 SAME, 1 LOUD (a reference where a string is wanted), and 9 refused by other decisions (4 `scalar(...)` of a list assignment or of a `split`, which `scalar` does not take, one of them still open; 2 `$_` or `$b`; 1 `split "."`, D356; 1 a list on the left of `=~`; 1 a loop's variable assigned). In all **1,686 SAME, 199 LOUD, 239 REFUSED, 4 UNJUDGED, no WRONG**.
- **Examples**: the helpers that stood in for `split` are left as they
  were written; `BENDS.md` says the forms they needed are in.
- **Left for 20c**: `s///`, agreed (D352 to D355), and D361's words for
  `1 while COND;`.

#### 20c, as built (2026-12-03)

**Built** the same day as 20a and 20b (D352 to D355, D360, D361; D364 has
what the build chose where they left room, and two places where it
refuses more than D353 agreed). By its own reading the largest of the
three, between medium and large where the proposal had each part medium
or less: every pass of the compiler, and a loop the generated code
drives.

- **What is in**: `s/PATTERN/REPLACEMENT/FLAGS`, with `/` or two parts in
  brackets (blanks and new lines between, no `#`), the flags `g i m s x`
  and `e` and `r`; the replacement a string by a string's rules, `$1` to
  `$9`, `${1}` and `$&` in it the match being replaced, a key or an index
  too (`$h{$1}`, D364); `/e`, one expression; the place as a `tr`'s
  (D354), worked out once (T928) and stored once, only when something was
  replaced (T900, T906); the count, or false (T896); under `/r` the new
  string, or the value as it was (T927); `s///` of `$_` alone, under `/r`
  (D360). Every refusal of D352 to D355 and D360, and D361's words for a
  statement perl is silent of.
- **How**: the lexer reads an `s` into a token of the pattern as written
  and the replacement as a string's pieces, a group a piece of its own;
  under `/e` the token is followed by the code's own tokens, read where
  they stand in the file, to a `substEnd` where the closing delimiter is,
  each part's end found first by perl's rule (T936). The parser compiles
  the pattern, reads the replacement (one expression under `/e`, and no
  group past the pattern's), and holds the left side to D354 as for a
  `tr`. The checker counts an `s///` without `/r` as a change of its
  place, as a changing `tr` is counted (D355), and keeps out of `/e` code
  what D353 keeps out. The generator makes the loop: the place's value
  read and made a string, every match found at once by
  `runtime/subst.c` into a list of bounds a slot holds (D364), then for
  each match the replacement worked out, `$1` read from the bounds, and
  added with the text before it to the new string, which grows in a
  buffer as `.=`'s does (D326); after the last, the rest, and the store.
  Nothing of the matcher's is held while the program's code runs, so a
  `die` out of an `/e` leaves nothing to free.
- **Found building it**: an element on the left was made before it was
  read, as a `tr`'s is, so an `s///` that replaced nothing faulted on an
  array a `foreach` is over (mended before any test: it is read, and
  stored through the same index only when something was replaced, D364);
  `$s =~ tr/a// / 2`, refused since 20a as a pattern that never ends
  (T940: the lexer did not count a `tr` as a value); `s/(\w+)/$h{$1}/g`,
  the commonest replacement there is, refused by the string's rule for a
  key (taken, D364); D353's reason for refusing a `split` or a `tr` in
  `/e` code is not perl's (perl runs them without touching `$1`: they
  stay refused, with true words, D364); perl warns of `s///r` alone after
  a bracketed assignment, where it is silent of `tr///r` (D364); and a
  claim of the build's own, written from an earlier probe rather than
  run, that `claims.py` refused (20c-runs-past).
- **Tests**: t/9000 to t/9016, `same`, and t/9017 to t/9024, faults, from
  `briefs/step20c-tests.py`; t/9040 to t/9098, refusals, from
  `briefs/step20c-refusals.py`; t/9110 to t/9112 from `t/models/subst.py`,
  the substitution written by the definition over step 19's model of the
  matcher, 480 cases of `/g`, the first match, `/r` and a string
  replacement, which perl was held to before the compiler was, and which
  goes red when made to take split's rule for empty matches or to drop the
  text after the last match. t/5408, t/5468 and t/8886, refusals of
  `s///` from steps 19 and 20a, are `same` tests now. Broken on purpose
  (`briefs/step20c-mutations.py`): 46 ways, in the lexer, the parser, the
  checker, the generator and the runtime. Two were not caught at first:
  `$1++` (no test had the step after the group; t/9098 has it) and a
  character past ASCII counted once a byte in the text kept between
  matches (t/9013 now prints a length). All 46 caught after.
- **The census**: of the probes that waited for step 20, the 80 that met
  `s///` first moved: 41 SAME, 1 LOUD (an undef joined, D48), and 38
  refused by other decisions (15 a change of `$_` or a loop's variable,
  D17 and D360; 4 `our` or `bless`; 3 `/ee` or an `/e` of statements,
  D353; 2 D76; 2 `$1` after a match, D228; 2 D56; 3 open refusals of
  earlier steps; 1 each of D227, D20, D13, D78, D352, D111 and D55). The
  7 left wait for `qr` (20d). In all **1,727 SAME, 200 LOUD, 197
  REFUSED, 4 UNJUDGED, no WRONG**.
- **Left for 20d**: `qr`, `\Q$x\E`, named captures and `%+`, outlined.

### 21. Files and the outside

Built: 21a (stdin, `@ARGV`, `%ENV`, `exit`), 21b (files and handles) and 21c (file tests, `unlink`, `rename`, `mkdir`, `rmdir`, directories; D399 to D406). The proposals, reviews and "as built" accounts are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md). Left, each refused by name until a program asks (D399): the other file tests, `stat`, `chmod`, `chdir`, links, `glob`. **Open** (D406, T990): a write handle held only by a cycle, which a collection closes and perl never does; 21d below proposes the mend.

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


### 22. Numbers and time

Built: 22a to 22c (numeric functions, bit operators, `rand`/`srand`, the virtual clock) and 22d (`gmtime`, `localtime`, `sleep`, `floor`, `ceil`; D407 to D410). `times` and `use integer` are cut (D411, D412). The proposals, reviews and "as built" accounts are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md).

#### 22e: the numeric operators' Int branch in place (proposed 2026-12-05; amended after its review, 2026-12-07)

*Nothing here gives a Perl program a new meaning, and nothing here reads
a type. Each operator below has a branch for two operands that are Ints
or Bools. The generated C would take that branch in place and call the
runtime's operator for every other pair, so the answer is the runtime's
own for every pair. Four questions, each with options and a
recommendation. **Reviewed adversarially on 2026-12-07
(`briefs/step22e-review/`, T1002)**: no program printed what perl does
not, and the golden suite passed through it under both compilers. But a
sub that recurses to D68's limit would die by a signal where it faults
today, since each inline copy makes the C frame larger (Q4). And the
same is true today under clang, without 22e, for a long enough sub. The
text below is as amended; "What the review changed" at its end has the
account.
The Size line was not held to the workbench's `MODELS.md`, which this
session cannot read. Size, by my reading: small. A dozen inline
functions in `rt.h`, the generator writing their names, and the runtime's
own test of them.*

*Where it came from: step 26's first text, which did this on the
checker's proof (step 26, "What the first text was"). Its helpers tested
the tags always, so as not to trust the proof; and a helper that tests
the tags needs no proof.*

**What it is for.** In a program's C, every `+`, `<` or `if` is a call
into the runtime. The runtime's operator asks what each operand is
(`numeric`: an Int, a Num, a string of one of D40's shapes, a Bool),
then D35's question, then D40's and D45's, and only then adds. For two
Ints all of that ends in one branch. Measured (`briefs/step22e/measure.py`),
each of `bench/`'s 23 programs as the compiler writes it, and the same C
with the operators' Int branch in place, both at `-O0` against one
runtime. By turns at the largest size, the least of 5 runs, and each
pair's output held to each other:

| | gcc | clang |
|---|---|---|
| geometric mean over the 23 | 0.82x | 0.90x |
| `arith` | 0.37x | 0.52x |
| `calls` | 0.42x | 0.68x |
| `life` | 0.64x | 0.78x |
| `bf` | 0.70x | 0.74x |
| `objects` | 0.71x | 0.91x |
| `trees` | 0.75x | 0.88x |
| `grey-mlp` | 0.76x | 0.84x |
| the slowest after | `append` 1.06x, `regex` 1.05x | `grey-flow` 1.07x, `nbody` 1.05x |
| the C compiler's time over a program's file | 1.04x to 1.66x | 0.90x to 1.67x |

The slowest under gcc are within this machine's noise. Under clang
`grey-flow` was 1.04x in another run, and may be a real cost of a larger
function for programs with little arithmetic. The compiler's time is the
C compiler's alone: 0.02s to 0.03s for a small program, and for
`grey-mlp`'s 0.69s to 1.03s under gcc. The rest of the driver's time
does not move (`make bench` reports 0.2s in all for a small program and
1.1s to 1.3s for a port).

**The facts it turns on.**

1. **For two Ints or Bools, each operator is one branch**, read from
   `rt.c`. `numeric` gives each operand `is_int` and `plain`, and
   neither `soft` nor `split`, so `two_answers` (D45) and `soft_pair`
   (D40) cannot fault and the doubles are never reached. What is left:
   - `+` and `-` give the exact answer or `integer overflow`;
   - `*` gives the exact answer or `integer overflow`;
   - `%` faults `modulus by zero`, gives 0 by -1, and otherwise C's
     remainder moved to the right operand's sign;
   - `++` on an Int adds 1, or `integer overflow`;
   - a comparison compares the integers, a Bool as its 1 or 0 (D47);
   - an `if`'s truth is the payload's being other than 0.
   A fault's words are the runtime's.
2. **The test is of the tags, as the program runs**, so a value's
   history (D23) and its type, if it has one, play no part. The rule
   that every runtime operator checks its operands' tags and faults by
   name still holds: the branch is taken only when both tags say Int or
   Bool, and the runtime's operator does the rest.
3. **The program's C is compiled at `-O0`**, where gcc and clang inline
   a function marked `always_inline` and nothing else. So each
   operation stays one call in the C, as D31 has it, and becomes no call
   in the binary. **But at `-O0` each inlined copy keeps stack slots of
   its own** (T1002): a function's C frame grows with the operations in
   it, by about 84 bytes an operation under clang with 22e against 24
   today, and about 8 under gcc against 0 today (the review's
   `stack/`).
4. **The branch makes nothing**: no string, no block. The collector and
   its knobs (D63) see no difference.
5. **It is held by enumeration** (`briefs/step22e/equiv.c`). Each fast
   operator, the 18 of Q1's (a) and (b), is run against the runtime's
   own over 29 values: 22 Ints at
   the edges (among them 0, ±1, ±7, 2^31, the square root of 2^63 either side,
   2^53 and 2^53 + 1, 2^62, the ends and one in), both Bools, four Nums
   and undef. That is every pair, each case in a child of its own, what
   it printed or its fault's words and its exit compared: 11,078 cases,
   none different, under gcc and under clang. Made to fail on purpose:
   with the sign rule of `%` taken out 166 cases differ, and with the
   overflow test of `*` taken out 197. (9,309 cases, as the review ran
   it, before the five operators the review found missing were added.)

**Q1. Which operators.**

- (a) **As measured**: `+`, `-`, `*`, `%`, `+=` (the runtime's
  `rt_add_to`, which reads an undef as 0, and falls back on one), `++`,
  the six numeric comparisons, and a test of a value that is true
  (`rt_is_true`: an `if`'s, a `?:`'s, `&&`'s, `and`'s). Also, not
  measured but the same shape: `--` and `-=` (`rt_dec`, `rt_sub_from`),
  and a test of a value that is false (`rt_is_false`: a `while`'s, an
  `unless`'s, a C-style `for`'s, `||`'s, `or`'s and `||=`'s).
- (b) As (a), and unary minus and `<=>`: as simple, and rarer.
- Each of these is in `equiv.c`, (a)'s and (b)'s alike, and was there
  before it was in the text. An operator given a twin later goes into
  `equiv.c` first, with a breakage of its own.
- (c) As (a), and the Num branch. Two Nums are not one branch: a whole
  Num below 2^53 is integral and is added as an integer (D35). The
  helper would be most of the runtime's operator, a second copy of
  D35's rules to keep in step.

**Recommended: (a)**, with (b)'s two if the enumeration takes them as
easily. (c) is not one branch, and is not this.

**Q2. Where the branch is written.**

- (a) **New names in `rt.h`**, each an `always_inline` function: the
  branch, and a call of the runtime's operator, which keeps its name and
  its code. The generator writes the new names, always as it writes
  the call and never by a pass over the C text (`measure.py`'s rename
  by text would rewrite a C string too: the review's finding 6). For
  the operators, `++`, `--` and `OP=`, it takes them from `names.ts`'s
  rows, which name the runtime's functions. For a test's truth, from
  six rows of `names.ts` (`&&`, `||`, `and`, `or`, `&&=`, `||=`) and
  from ten lines of `codegen.ts` that write `rt_is_true` and
  `rt_is_false` themselves. The runtime's own calls of its operators are
  as they are.
- (b) The runtime's operators renamed, and their old names the inline
  functions. The generator does not change, and the runtime's own calls
  get the branch too.

**Recommended: (a).** The enumeration holds each new name to the old one
it falls back on, which (b) would rename out from under it. And what the
runtime calls internally is not measured here.

**Q3. The C compiler's time.**

- (a) **Accept it**: a quarter to two thirds more of the C compiler's
  time for a program of much arithmetic, a few hundredths of a second
  for a small one, under a second for the ports.
- (b) The branch in place only inside a loop. The generator would have
  to know where it is, for less.

**Recommended: (a).** The statement count, which is what a C compiler is
slow over (D31's 36 seconds at `-O1`), does not change.

**Q4. The C stack** (T1002). D68's limit counts each open frame as 16
bytes a slot and 1 KB a call, and is sound only while every C frame fits
that. The review found two things. Today, without 22e, under clang, a
sub of 52 statements that recurses to the limit dies by SIGSEGV where
gcc faults; 45 hold. With 22e, clang dies from about 15 statements and
gcc between 200 and 250.

- (a) **D68's mend first, proposed on its own, and 22e built on it.** The
  bug is in the tree today, on the compiler the Mac uses, and 22e only
  makes it nearer. The mend makes what `rt_enter` is told cover the C
  frame the compiler makes, whatever is inlined. Whether it does that
  by counting each function's operations against a bound measured for
  each compiler, or by asking the stack itself (which D68 chose not to
  do, for step 29's sake), is that proposal's question. 22e's build then
  measures its own frames against the mend's count.
- (b) 22e counts its own copies: the generator tells `rt_enter` the
  inline operations in the function, at a bound measured for 22e's
  helpers under each compiler, and leaves today's clang bug to D68.
- (c) Copies that keep no slots. Not found: at `-O0` an inlined
  function's locals are given slots, and a macro's temporaries would be
  too. Nor would it mend today's bug.

**Recommended: (a).** A count that is not sound today should not be
built on, and one mend of it serves both.

**How the build would be held.**

- `equiv.c` becomes one of the runtime's own tests (`runtime/tests/`),
  under gcc and clang, with its two breakages as tests that must fail.
- **The stack**: the review's `stack/natural.pl`, and `stack/gen.py`'s
  subs of 15, 52, 200 and 250 statements, each recursing to the limit,
  must fault `recursion too deep` under both compilers. T1002's bounded
  program is the golden test, perl printing `24` for it, with its
  expected output worked out by hand as D68's fault. And a frame's size
  is measured against what `rt_enter` was told, for each benchmark's
  subs, under both compilers.
- The golden suite under gcc and clang, and `make sanitize`. The
  overflow tests are the compiler's builtins, and `%` answers -1 before
  C's `%` sees it.
- `make bench` before and after: the gain held, and any program slower
  by more than its noise looked at.
- Breakages (`briefs/step22e-mutations.py`), each made to go red: the
  sign rule of `%`; the overflow test of `+`, `-`, `*`, `--` and unary
  minus; a Bool read as other than its 1 or 0; `rt_is_false`'s twin
  answering as `rt_is_true`'s; the fall-back calling another operator;
  the frame's count left as it was (the stack's tests must die).
- The census, `DIFFERENCES.md`, `SURFACE.md` and `LANGUAGE.md` do not
  move. `docs/guts/` quotes the runtime's C and draws its execution;
  what it says of an operator's call is checked by `make guts`.

**What the review changed** (`briefs/step22e-review/`, 2026-12-07). The
reader ran the golden suite through 22e as `measure.py` makes it: 4,423
tests under gcc and under clang, after making the suite fail on purpose.
None failed, and the 403 tests of `%`, `++`, `--`, `*`, `<=>` and an
overflow passed under clang with UBSan and ASan too. Fact 1 held against
`rt.c`, and no knob moved.
- **One change from today** (T1002). At `-O0` an inlined copy keeps
  slots of its own, so the C frame grows past what D68 counts, and a sub
  that recurses to the limit dies by a signal instead of faulting. Today,
  without 22e, clang does the same for a long enough sub. Fact 3 now
  says so, and Q4 asks what to do; the stack's programs join the tests.
- **One false claim.** A `while`'s test was said to be `rt_is_true`; it
  is `rt_is_false`, which nothing measured or enumerated. Q1 now names
  it apart.
- **Two wordings read two ways.** Q1 took `--` and `-=` while `equiv.c`
  held neither, nor (b)'s two. All five are now in `equiv.c` (11,078
  cases, none different), and Q1 says an operator goes there first.
  "About ten places" left out six rows of `names.ts`; Q2 now names
  both.
- **The evidence's tool.** `measure.py` renames by text, inside a C
  string too. No number moves, since no benchmark has such a string.
  Q2 now says the build writes the names in the generator.

### 23. The prelude, in the language

Referee: perl. Size: medium.

`lib/prelude.pl`, compiled into every program. Builtins that can be
written in the language move there from the runtime, with the same
tests. The 2007 idea: a small set of primitives, and the rest as
library.

### 24. Examples

Ports, each a golden test, each bending to the language (D8). The
table below. And one measurement, not a gate: Chalk's own `lib/`,
file by file, as REFUSED (and for what) or compiled. It is the subset
this language started from (D4), and the list of reasons is the
truest account of how far apart the two have grown.

**How the examples are held** (2026-11-27, the examples that no longer
wait). Each is `examples/NAME.pl` with `examples/NAME.expected` beside
it, which `t/run.sh` and `t/checks.py` already read as they read
`t/`: a `same` test like any other, its `.expected` written from perl
by the oracle and held to it under the eight seeds, and run under the
knobs. A file of `examples/` has a name and no number, so that it reads
as a program and not as a test; a header comment names where it came
from. The golden numbers 5800 to 5999 are kept for a reduced test of a
WRONG the examples find (none was found).

**Built, the first part** (2026-11-27): 54 programs, 30 to 160 lines,
3,900 in all: the table's Opal ports (factorial, Fibonacci, gcd, even
and odd, 99 bottles, Ackermann, Hanoi, Collatz, binomial, sum of
digits) grown into programs, and 44 of the author's own in the style a
Perl programmer writes (sorting and searching, n-queens, sudoku,
matrices, closures as stacks, queues, iterators and an event bus, a
bank and a shop with `die` and `try`, a pretty printer, Huffman,
Dijkstra, union-find, a topological sort, a Brainfuck interpreter, a
stack machine with an assembler, and more). **Every one prints what
perl prints; none is WRONG.** **`examples/BENDS.md`** records each
bend (D8) by decision: the Perl, the message, what was written, and a
judgement of how much a Perl programmer will resent it, with five
refusals it recommends loosening; what perl does in each is a row of
`docs/briefs/claims24.py`. The largest costs are not decisions but
steps still to come: `split` and regexes (19 programs) and `int` (16);
of the decisions, D108 (28 programs, mechanically) and `scalar`
without brackets (11, by no decision). The language caught three
mistakes of the author's that perl ran on (two undefs, D48; an
overflow perl printed as a fraction of doubles, D35). Crayon's 25
programs could not be read on this machine and are not ported;
Chalk's `lib/` measurement is not done.

**Built, the second part** (2026-11-29): grey-static's `functional/`,
`stream/` (less the three operations that want concurrency) and
`datatypes/util/`, 36 modules with 30 of their test files, as
`examples/grey-functional.pl`, `grey-stream.pl` and `grey-util.pl`
(333, 1,298 and 114 lines). Each prints what perl prints, which is what
the tests' own `@expected` say. `BENDS.md`, "grey-static: three ports",
has the bends: the one that costs most is D171 (no `sub` in a class, so
no class method: `Stream->of` is `stream_of`, 9 subs), then D18 (a
collector whose result is a list or a string, by a ternary, faults where
one value is wanted). The language caught nothing; the port found a bug
of grey-static's (`None()->or_else(...)` is always `None()`).

**Class methods, and the third part** (2026-11-29). Stevan asked for
class methods: **D323**, a `sub` in a class called on a class's name, on
`__CLASS__`, or on its own read-only first parameter, which may call
`new` too; reviewed before it was built (TRAPS T785 to T790, six programs
the first text would have let differ, each now refused or agreeing),
built with golden tests 8500 to 8509 (and 4120, which it was refused
by). The three programs above were written again with it, as grey-static
wrote them. Then `datatypes/numeric/`, Tensor, Scalar, Vector, Matrix
and `Tensor::Ops`, as `examples/grey-tensor.pl`, `grey-vector.pl` and
`grey-matrix.pl` with all of their tests but those of the overloaded
operators (2,342 checks, the tests turned by
`docs/briefs/grey-numeric-tests.py`): each prints what perl prints. The
port found three more bugs of grey-static's, two of its own tests
failing under perl among them (`BENDS.md`, "grey-static's numeric
classes").

**The fourth part** (2026-11-30): `concurrency/util/` and
`concurrency/reactive/`, the Executor, ScheduledExecutor, Promise and
Flow, as `examples/grey-executor.pl`, `grey-flow.pl` and
`grey-flow-more.pl` with 25 test files (449 checks, by
`docs/briefs/grey-concurrency-tests.py`), each printing what perl prints.
It is a loop of callbacks in plain Perl, so it needs nothing of the
runtime's; ScheduledExecutor's real clock is a simulated one. It found
`refaddr` unbuilt though In, built at **D324**. The actors
(`concurrency/actor/`) wait for step 29: they are made of attributes, a
method called through a value and a class named by a value, each refused
by design (`BENDS.md`, "grey-static's concurrency").

### 25, 26. Gradual types

Referee: perl, through the erasure. Size: large, twice.

25a to 25d are built; step 26 is proposed, below, as its first part. Annotations on variables, parameters, fields and
returns, checked over the tree and erased (`curlyc --erase` prints the
Perl); then types put to work, removing the runtime's checks where a
value's type is known, and turning D18's fault and several of D15's
into refusals. Starting points: Chalk's lattice and `Maybe[T]`
(`BACKGROUND.md`), Opal's typed builtins, Allium's tower. D2 holds:
erased, it's Perl.

**Evidence for step 26's proposal** (2026-12-05, decides nothing): five of
grey-static's class ports and six examples annotated, 37 bugs injected, and
what step 26 starts from counted in the C they compile to, in
[`briefs/step26-evidence/`](briefs/step26-evidence/README.md). Read it before
proposing; it also holds a bug in `curlyc --erase` (output cut at 64 KiB into a
pipe) that is not yet fixed.

#### 25a: scalars, parameters, returns and fields (built 2026-12-03, D365 to D373)

**As built**: as proposed and as its review amended it; the proposal,
the two readers' review of it (`briefs/step25-review/`, T941 to T955)
and what step 20 brought to it are in
[`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md), under step 25. The parser reads a
type before a declared scalar and `returns T` after a signature, and
keeps every token of one for `curlyc --erase` (`erase.ts`); a new pass
after the checker, `types.ts`, works out each expression's type from
`names.ts`'s rows and makes D368's three judgements at every place the
language writes a scalar variable or leaves a sub; the generator makes a
test after each such place and at a `returns` sub's one way out, and the
runtime has two functions for them (`type.c`). What the decisions left
to the build is D373: the return tested where the sub leaves and counted
there, a call's plain arguments held where the call is written, and the
generator stopping when a test the checker asked for is not in the C.

Tests t/9200 to t/9222 (annotated programs perl referees through the
erasure, three of them every result's type run over its edge values
under `CURLY_TYPE_CHECK_ALL`), t/9240 on (the refusals) and t/9310 on
(the type faults), all from `briefs/step25a-tests.py`; the unit tests of
`types.ts` and `erase.ts`; and 72 breakages (`briefs/step25a-mutations.py`),
with six of the oracle's own checks of an erasure (`--oracle`). The
oracle hands perl an annotated test's erasure at the test's own path,
holds the erasure to the file itself, compiles it too, and where perl
takes the file unerased holds the two runs to each other (D371);
`t/checks.py erasure` reads every Perl file of the tree twice, by the
parser and by a regular expression of its own, and the two agree on
which carry an annotation. The census did not move, and no golden test
written before the step changed.

**The review of the build** (`briefs/step25a-review/`): one hole, T956,
a store through an undef typed variable, which makes a container in it
and was no write to the checker; closed by a test where the runtime
makes the container (D373.11), with t/9349 to t/9352. And one gap in
what `LANGUAGE.md` said of which whole numbers are `Int`s, said now.
Nothing else it tried gave way: every result row over undef, a
reference, a Bool, an object and the empty string, every other
implicit write, reads before a `my` has run, every way out of a sub,
the erasure in odd layouts, and unannotated programs against the
compiler as it was before the step.

#### 25b: what is in a container (D374 to D382; 25b-i built 2026-12-03, 25b-ii 2026-12-04)

**25b-i, as built**: named containers, `my T @a`, `my T %h`, a slurpy
parameter, an array or hash field. Every array's and hash's block has
two words more, a stamp, nothing in a program with no annotation; the
generator stamps a typed container where its block is made, and stops
if one would get no stamp; the runtime holds every store of a value a
container did not already hold to the stamp, in ten places
(`rt.c`'s `held`), undef passing always, and under
`CURLY_TYPE_CHECK_ALL` every read too, in fifteen (`kept`). `types.ts`
gives a read of an element the type `Maybe[T]`, tests one written at a
typed place and refuses it through `?:` (D376), and refuses a plain
value stored where it cannot go (D379). What the decisions left to the
build is D381.

Tests t/9400 to t/9409 (annotated programs perl referees through the
erasure), t/9430 on (the refusals) and t/9460 on (the faults), from
`briefs/step25b-tests.py`; three more unit tests; 44 breakages
(`briefs/step25b-mutations.py`), the ten places a store is held each
taken out in turn. Four of 25a's refusals, of a type before a
container, are gone. The oracle's reading of which files are annotated
now takes a type before `@` and `%`, and its rule about a hash's order
reads an annotated test's erasure: both found by the oracle failing
loudly on the step's first tests.

**The review of the build** (`briefs/step25b/build-review/`): no hole.
Three gaps, each mended and tested: five reads the knob did not hold
to the stamp; a role's stamp, and a role-typed scalar, given what is
no object faulted in `does`'s words and not a type's; a typed slurpy
parameter's fault named a default's line. And `||`'s row, sharpened
(D381.3). It held under everything else the reader tried: every place
of the runtime that writes an element read against the generator; 110
static cases; 563 existing tests under the sanitizers with the knob;
the existing tests with every container given a type, 1,065 the same
and 265 stopped on a type with what came before it perl's; and 600
generated programs against perl, none differing.

**25b-ii, as built** (2026-12-04): `ArrayRef[T]` and `HashRef[T]`
(D377). Nothing of the runtime's blocks or stores moved: the stamp is
25b-i's. `types.ts` has one type more, a reference to a container of
a stamp, under `ArrayRef` or `HashRef` and under no other such type
but its own; `\@ints` has it, and a `[ ... ]` or `{ ... }` written at
a typed place (`expect`, called where a value is about to be read at
one) is given it, the generator making a new container, stamping it
and then assigning the list, so that each element goes through the
stores 25b-i holds. A reference of no known stamp is tested where it
reaches the typed place: `type.c` reads the stamp and asks that it be
the type's, tags and class. The generator stops if a `[ ... ]` the
type pass typed was not stamped. What D377 left to the build is D382:
which places are typed places, that an element read through a typed
reference is an `Any`, and the faults' words.

Tests t/9500 to t/9507 (annotated programs perl referees through the
erasure), t/9530 on (the refusals) and t/9570 on (the faults), from
`briefs/step25b-ii-tests.py`; two more unit tests; 44 breakages
(`briefs/step25b-ii-mutations.py`). One of 25a's refusals is gone
(t/9245) and two tests' words moved (t/9246, t/9432). The census did
not move. **Not built, and the first thing 25c is asked**: a `[ ... ]`
given to a method or among the pairs of `new` is no typed place, and
faults at the typed parameter or field (D382.1).

**The review of the build** (`briefs/step25b-ii/build-review/`): no
hole, nothing WRONG, no `internal:`, and no program with no annotation
changed (the generated C of 1,074 programs against the commit before:
the 20 that differ are this step's tests). Two gaps, each mended. The
language's account said an argument of a sub called by name is a typed
place and left out D373.4's condition, that each argument before it is
one plain value, so `total(uc($l), [1, 2])` faulted with nothing said
of why: said now. And a refusal's advice, "a copy written here", was
given behind `?:` and in a list assignment, where a copy written there
has no stamp and faults: the words now say where the copy is to be
written. It held under what else the reader tried: every typed place
against every way of having a reference, 4,222 generated programs each
ending in a store that would show a reference wrongly let in, none
shown; 122 other ways of writing a typed scalar or leaving a sub; 175
stores that make their element; and about 215 probes by hand. Noted
and left: `my ArrayRef[Int] %rows` is refused in the lexer's words, as
`my Maybe[Str] %h` is (D381.7); and a blank inside a type's brackets,
`Maybe[ Int ]`, which the parser takes and the oracle's own reading
does not, so that `t/checks.py erasure` fails on such a file, loudly:
25a's, and not mended here.

The proposal for both parts, as agreed:

**Answered** (Stevan, 2026-12-03, each question put to him in turn):
(a) to all seven, as the review amended them. Q1 is D374 (the stamp in
the container), Q2 D375 (an element is of its type or undef), Q3 D376
(a read is a `Maybe[T]`, tested where it is written at a typed place),
Q4 D377 (a reference's type is the stamp, exactly), Q5 D378 (classes
and roles), Q6 D379 (no nesting; plain values refused), Q7 D380 (two
parts, 25b-i and then 25b-ii). Building 25b-i waits for his word. The
proposal as it was put:

*Nothing here gives a Perl program a new meaning, and a program with no
annotation prints what it printed. It does change the runtime for every
program: one question below is whether each array and hash carries a
word or two more. Seven questions, each with options and a
recommendation. **Reviewed adversarially the same day
(`briefs/step25b/review/`, T957 to T963): the first text had a hole,
two more its wording invited, and an answer to Q4 that the review
argued down. Three recommendations moved (Q2, Q3, Q4), and the text
below is as amended; "What the review changed" at its end has the
account.** The Size line was not held to the workbench's `MODELS.md`,
which the session could not read. Size, by my reading: large, about
25a's, most of it in the runtime this time.*

**What it is for.** `my Int @a`, `my Str %h`, a slurpy `Int @rest`,
`field Point @items`, and on a reference `ArrayRef[Int]` and
`HashRef[Str]`: 25a refuses each by name (D372). A hash's type is its
values'; its keys are strings, as they are.

**The one fact everything turns on.** A scalar variable is written only
where the source names it, which is why 25a could find every write in
the tree, once `\$n` was refused (D370). A container is not: a
reference to it is the ordinary way to hand it to a sub, and whoever
holds the reference can put anything in it.

    my @a = (1, 2, 3); my $r = \@a; push @$r, "four"; say "@a";    # 1 2 3 four

(perl and the compiler, 2026-12-03.) So the test of an element cannot
be found by reading the tree, as a scalar's was. Either the container
itself knows what it may hold, or the reference is refused, or the
annotation promises nothing.

**What perl does at a container's edges**, each run under 5.42.0 and
under the compiler as it is, which agree on every row (the review
reran them all):

| Program (after `use v5.42;`) | Both print |
|---|---|
| `my @a = (1, 2); my $x = $a[5];` and `defined($x)` | undef: an element that is not there |
| `my @a; $a[3] = 1; say scalar(@a);` and `defined($a[0])` | `4`, undef: a store past the end leaves undefs before it |
| `my @a = (1); $#a = 3;` and `defined($a[2])` | undef: so does `$#a = N` |
| `my %h = (k => 1); my $x = $h{zz};` | undef, and `exists` says not there |
| `my @a = (1, 2); pop @a; pop @a; my $z = pop @a;` | undef: `pop` and `shift` of nothing |
| `sub risky { die "no\n" } my %count; try { $count{k} += risky(); } catch ($e) { }` and `exists $count{k}`, `defined $count{k}` | there, and undef: `OP=` makes the element before its right side runs (T957); `=` does not |
| `my @seen; $seen[$_]++ for (3, 1, 3); say scalar(@seen), " ", join(",", map { $_ // 0 } @seen);` | `4 0,1,0,2`: the counting idiom is made of holes (T962) |
| `f(); my @a; say "@a"; sub f { push @a, "x"; }` | `x`: a named sub reaches a file's array before its `my`, and the `my` does not empty it (T959) |
| `my %h = (1 => 2); for my Int $k (keys %h) { }` | (25a) `fault: type: $k is Int, and was given a Str`: a key is a string |
| `for my Int $n (split /,/, "1,2") { }` | (25a) the same fault: `split` gives strings; `map { int($_) }` over it gives Ints |
| `sort { $a <=> $b } @a`, `reverse`, `grep`, `values %h` | the values as they were, tags and all |
| `class Point { } my Point @ps = ("no point", 3); say "@ps";`, unerased | `no point 3`: `my CLASS @a` is Perl, as `my CLASS $x` is (T963, T945); `sub f(Int @rest)`, `field Int @items` and `my ArrayRef[Int] $r` die as perl compiles them |

**What it costs every program for a container to carry a type**
(`briefs/step25b/measure.py`). The runtime patched in a copy: one word
more in each array and hash, and a test of it at each element stored
one at a time, at each read, or both; seven benchmarks that live on
containers, each at its largest size, the runs by turns, the least
kept. No container in them has a type, so this is the price of the
test being there. Three runs of it, the first two before the review
mended where one test stood:

| all seven, over the runtime as it is | on a write | on a read | both |
|---|---|---|---|
| the proposer's first run | -1.0% | -0.1% | -2.5% |
| the reviewer's | +1.3% | +6.2% | +5.1% |
| after the mend | +0.3% | -0.2% | +0.3% |

One program at a time the numbers move by 15% either way from run to
run. So **the cost cannot be told from nothing on this machine, and is
bounded at about 5% either way**: no tighter. The first text said "the
measurement says the test is cheap", which it does not. What is certain
is the memory: a word on a block of 80 bytes for every array and hash,
two with Q5 (a).

**Q1. Where the type lives.**

- (a) **In the container** ("reified"): each array and hash has a
  stamp, what its elements may be, none for a container with no type.
  Every store of an element is tested against it by the runtime,
  whoever stores and through whatever reference. Recommended. It is
  sound by construction, where 25a had to find every write in the tree
  and its reviews found three it had not (T942 to T956); `\@a` stays
  allowed; `ArrayRef[Int]` can exist; and it is the only form step 26
  can build an array of unboxed Ints on. The cost is the word and the
  test above, and that the runtime has 37 places that write an element,
  each to be found (Q7 has how). **The stamp is put on as the block is
  made**, where the scope is entered, and not at the `my` (T959: by
  then a named sub may have pushed to it).
- (b) **In the name alone**: `my Int @a` is checked wherever the
  source writes `@a`, as a scalar is, and `\@a` of a typed container
  is refused, as `\$n` is. No change to the runtime. But a typed array
  can then never be handed to a sub by reference, which is how Perl
  hands arrays about, and `ArrayRef[Int]` cannot exist at all.
- (c) **Nowhere** ("transient"): nothing is tested on a write; an
  element is tested when it is read into a typed place. No change to
  the runtime's blocks. A wrong `push` then faults somewhere else,
  later, at a read, and the annotation on the container promises
  nothing, to the reader or to step 26.

**Q2. Undef in a typed container.** The first text made a store that
leaves a hole a fault, so that every element there is would be of the
type. The review ended that: `$count{$k}++` and `$a[$i] += $x` make
their element undef *before* the right side runs, and a `die` there,
caught, leaves it (T957); to fault that making is to fault the
commonest line a typed hash has. And the arrays worth a type are the
ones filled out of order: a count by index, a memo, a sieve (T962).

- (a) **An element of a typed container is of its type or undef,
  always**: the stamp tests a value that is stored, and undef passes.
  A store past the end, `$#a = N`, `undef $a[0]` and `OP=` are as they
  were. Recommended, as amended: it is what Perl's containers are.
  `my Maybe[Int] @a` then says nothing `my Int @a` does not, and is
  refused as written twice. What it costs: step 26 cannot hold such an
  array as bare `int64_t`s without also keeping which are there.
- (b) No undef in a container whose type does not hold it: the first
  text's answer. Sound only if `OP=` on an element that is not there
  is a fault too, which stops `$count{$k}++`.

**Q3. What a read of an element is.** By Q2 it is a `T` or undef, and
the compiler cannot know which.

- (a) **A `Maybe[T]`; and a read written at a typed place is tested
  there and not refused**: `my Int $x = $a[$i];`, `return $h{$k};` in
  a `returns Int`, `my Int $y = pop @a;` compile, and fault if nothing
  was there, as an `Any` would. Through anything else it is a
  `Maybe[T]` like any other: `my Int $x = $c ? $a[5] : 0;` is refused,
  and written `$a[5] // 0`. Recommended, as amended. The first text
  called a read "a `T`, tested where it reaches a typed place", and a
  `T` goes through `?:` and `||` as proven: undef in an `Int` with
  nothing said (T958). Operators are not typed places (D368), so
  `$total += $a[$i]` is untouched.
- (b) A `Maybe[T]`, with no exception: `my Int $x = $a[$i] // 0;`
  and nothing less. One rule fewer, and a `//` at every read until
  25d.
- (c) `Any`: what an element is today. No rule at all; `my Bool $b =
  $ints[0];` then compiles and faults where (a) refuses it.

**Q4. What an `ArrayRef[T]` takes.** A value reaching such a place is
a reference to a container that has a stamp, or has none.

- (a) **One whose stamp is `T`, exactly; and `[ ... ]` or `{ ... }`
  written at a typed place is made with that stamp.** Recommended, as
  amended. `my ArrayRef[Int] $r = [1, 2, 3];`, `total([map { int($_) }
  @words])` and `total(\@ints)` of a `my Int @ints` work. A container
  with no type does not go in: `total(\@plain)` is a fault, and
  `total([@plain])` is how it is said, a copy made with the stamp,
  each element tested as it is stored. An `Int` array is not an
  `ArrayRef[Num]`: the type of a reference is the stamp of what it
  points at, so what may be stored through it is known as the program
  compiles, which is what step 26 needs of it. The price is that
  `sum(ArrayRef[Num] $xs)` does not take a `my Int @a`; a programmer
  who wants both writes `Num`.
- (b) **Adoption**, the first text's answer: a container with no
  stamp is walked, every element, and stamped `T` from then on; one
  stamped under `T` is taken. `total(\@plain)` works. The review's
  case against it (T960, T961): whether a program runs comes to
  depend on the order of two calls that only read (`show($e)` wanting
  `ArrayRef[Str]` and then `total($e)` wanting `ArrayRef[Int]` faults,
  the other order does not, and an empty array is stamped by whoever
  sees it first); a file with no annotation in it faults at its own
  `push`, because a sub in another file once looked at its array; an
  `Int` array taken as `ArrayRef[Num]` faults a store of `2.5`
  through it with every annotation satisfied, so no store through a
  reference could ever lose its test at step 26.
- (c) A container with no stamp is walked each time and never
  stamped. Nothing at a distance; a walk at every call, and no
  promise after it.

**Q5. A class's or a role's name as an element's type.** `my Point
@ps`, `ArrayRef[Shape]`.

- (a) **In**. Recommended: a list of objects is what a typed program
  of classes is made of. An element of `my Shape @shapes` may be a
  `Square`; the stamp is `Shape`, and by Q4 a `my Square @sq` is no
  `ArrayRef[Shape]`. The stamp is a mask and a class, two words.
- (b) The nine built-in names only, first: one word.

**Q6. A type inside a type, and what is refused as it compiles.**

- (a) **No nesting in 25b**: an element's type is one of 25a's, so
  `my ArrayRef @rows` says each row is an array and nothing of what
  is in it; `ArrayRef[ArrayRef[Int]]` is refused by name. **And the
  compiler refuses a plain value written where it cannot go**: `push
  @ints, "x"`, `$ints[0] = "x"`, `my Int @a = (1, "two")`, and a
  reference whose own type cannot fit, `my ArrayRef[Int] $r =
  \@strs`. Everything else, a list from a call, a `map`, a `split`,
  is the runtime's, which tests every store. Recommended: 25a's rule
  for a list (D368, T943), and a stamp that is a mask and a class.
- (b) Nesting in: a stamp is then a description that can hold
  another, and the store's test walks it. The honest shape of nested
  data, and machinery; a later part.
- (c) Types for lists: what `map`, `grep`, `sort`, `keys` and `split`
  give, so that `my Int @n = split /,/, $s;` is refused and not a
  fault. A row for every list builtin. Later, if programs ask.

**Q7. How it is cut and held.**

- **25b-i**: named containers, `my T @a`, `my T %h`, a slurpy
  parameter, a field: the stamp, the stores, the reads (Q1 to Q3, Q5,
  Q6). **25b-ii**: `ArrayRef[T]` and `HashRef[T]` (Q4). Recommended as
  two parts, built one after the other on these answers; the second
  is small once the first is in.
- **How the 37 places are found**, which is the build's risk as "every
  way a scalar is written" was 25a's. Not by reading: under
  `CURLY_TYPE_CHECK_ALL`, which every test runs under, each *read* of
  an element of a stamped container is tested against the stamp too
  (undef passing, and a deleted pair's slot skipped), and its failing
  is `internal:`, the runtime's bug. A store the build missed then
  shows the first time any test reads what it wrote. And each place
  broken on purpose, as 25a's 72 were.

**What the answers above settle besides**, each a line the first text
did not have and the review asked for:

- A copy is a new container with no stamp: `my @b = @ints;`,
  `[@ints]` (but for Q4's `[ ... ]` at a typed place), `{%h}`.
  `@a = ()` and `undef @a` keep the stamp, which is never changed or
  taken off.
- A block made anew each time a loop's body is entered is stamped
  each time.
- `my Any @a` and `ArrayRef[Any]` are `my @a` and `ArrayRef`: no
  stamp, and nothing asked of one.
- `@ARGV`, `%ENV`, and an instance of a class with a representation
  have no stamp, and so are no `ArrayRef[T]` or `HashRef[T]`; a
  typed copy is.
- `\@ints` is an `ArrayRef[Int]`; `scalar(@a)` and `$#a` are `Int`s;
  a slice, `keys`, `values` and every other list is untyped, its
  values tested where they are stored or bound.
- A typed slurpy parameter is stamped and then filled, each argument
  tested as it is stored; the fault names the call's line, as a
  scalar parameter's does.
- A fault at a store names the container's type and what was given,
  and the place where the store is written: `type: an element of an
  Int array was given a Str`. It cannot name a variable: the
  container may have none.

**How it moves the documents.** The census: not at all (no probe has
an annotation). `SURFACE.md`: the Later row of 25b becomes In, with
Q4's fault. `DIFFERENCES.md`: `my Dog @pack`, which perl has and which
checks nothing there, joins `my Dog $spot`'s row (T963); every other
decision says nothing. `LANGUAGE.md`: "Types" gains the containers.
`DESIGN.md`: a container's block is a word or two longer, which D25's
account says. The erasure: `my Int @a` is blanked as `my Int $n` is,
and the parser reads it already, to refuse it.

**Left alone**: D370 (`\$n` of a typed scalar stays refused: a cell
carries no stamp, and could by the same means, later); a hash's keys
(strings); what a sub returns where a list is wanted (untyped: `returns`
is one value, D368, and a list goes back as an `ArrayRef[T]`); 25c
and 25d.

**What the review changed** (`briefs/step25b/review/FINDINGS.md`). Q2
was "a hole is a fault": T957 and T962 ended it, and with it the old
Q2's answer, now Q3, which T958 showed was unsound as worded. Q4 was
adoption: T960 and T961 are the case against, and it is now (b), kept
for you to choose with the case beside it. The stamp's moment (T959),
the lines under "settle besides", and the measurement's words and its
mended script (F9) are the review's too. What it tried and could not
break: no element is written but through its container (a loop's
variable, `$_` and `\$a[1]` are read-only or refused already); `=`
with a dying right side leaves no element; a store through an element
that makes a container ends in the runtime's ordinary put; `sort`,
`reverse`, `splice` and slices copy values with their tags; and no
order of typed places left a typed scalar pointing at a container with
an element outside its type, under either answer to Q4.

#### 25c: method calls, overrides, a requirement's return (built 2026-12-04, D383 to D390)

**As built**: as agreed, and D390 for what the decisions left. Nothing
in the runtime. The parser reads `returns T` on a role's requirement,
and `compose.ts` keeps a role's requirements beside the class it makes
of the role. `types.ts` has what a method says of itself (`sigOf`: a
method's `returns` and its parameters' types, a typed scalar field's
reader and writer); D385's rule, each class as the resolver has it,
its table of the methods it ends with, held to its parent's and its
roles' (`keeps`); a method call's type from its receiver's (D383,
D387), a method the type has not (D384), and the arguments and the
pairs of `NAME->new` held where they are written (`held`, D386), a
`[ ... ]` there given the place's stamp by 25b-ii's `expect`. The
generator tests a call the checker typed where one value is wanted of
it, under `CURLY_TYPE_CHECK_ALL` alone. The oracle's own reading of an
annotation takes `returns T;`.

Tests t/9600 to t/9610 (annotated programs perl referees through the
erasure), t/9630 on (the refusals), t/9680 on (the faults), and t/9710
on D385's table (D389): sixteen rows, who declares against who gives
the class its method, each a program that keeps to the declaration,
run the same as perl under the knob, and one that does not, refused;
all from `briefs/step25c-tests.py`. Four more unit tests; 48 breakages
(`briefs/step25c-mutations.py`). No golden test written before the
step changed but one of 25b-ii's, whose fault 25c takes away; the
census did not move.

**The review of the build** (`briefs/step25c/build-review/`): no hole.
Nothing ran to `internal:` under the knob, nothing that exited 0
differed from perl, and no program with no annotation changed (all
10,460 of the tree's through the compiler before and after: the same C
or the same refusal). One gap, mended and tested: a class whose
method is the reader of a field with no type was told to "write
returns Int", which a reader has nowhere to write; it is told now to
give the field the type. What the reader threw at D385: the review of
the proposal's 58 programs again; 4,320 generated layouts, eleven ways
of declaring a return against nine givers of the method, each that
compiles called through sixteen kinds of receiver; 3,533 hierarchies
drawn at random; every pair of 22 types as an override; 460 layouts
of parameters with nine argument lists each, in which no `[ ... ]` was
stamped with a type the method that ran did not want. Its generators
were seen to go red on a copy with the rule taken out. Noted and
left: two requirements of one name in one role are refused in words
that say "required and defined" (T826's, older than the step); a
role's field is named of the class at `new` and of the role at its
writer; `$self->SUPER::m` of a parent's class method is refused as it
was before the step, where perl runs it; and a comment that reads
`returns Str;` makes the oracle's own reading call a file annotated,
loudly, as `# my Int $x` already did.

A sub's own type, `CodeRef` with its insides, is not built (D389).


**Answered** (Stevan, 2026-12-04, each question put to him in turn):
(a) to all seven, as the review amended them, and "Build it now". Q1
is D383, Q2 D384, Q3 D385, Q4 D386, Q5 D387, Q6 D388, Q7 and Q8 D389.
The proposal as it was put:

*Nothing here gives a Perl program a new meaning, and a program with no
annotation compiles as it did and prints what it printed. Under the
recommendations the runtime does not change at all. Eight questions,
each with options and a recommendation. **Reviewed adversarially the
same day (`briefs/step25c-review/`, T964 to T969): the first text's
recommendations stood, but four of its sentences were holes as worded
and two invited a wrong refusal; the text below is as amended, and
"What the review changed" at its end has the account.** The Size line
was not held to the workbench's `MODELS.md`, which the session could
not read. Size, by my reading: medium to large with Q7 (a), about
25a's: the type pass mostly, with the parser and `compose.ts` for Q6,
the generator for the tests and stamps at calls, and the oracle's own
reading of an annotation; nothing in the runtime. Large and more with
Q7 (b).*

**What it is for.** `my Shape $s = ...; my Num $a = $s->area;`: today
`$s->area` is an `Any` whatever `area` declares, tested where it lands.
25c gives a method call through a typed receiver the type its method
declares; holds an override to what it overrides; refuses at the call
what cannot fit a method's parameter; makes a `[ ... ]` given to a
method or to `new` a typed place (what D382.1 left); and asks whether a
role's required method and a sub's reference have types.

**The three facts everything turns on.**

1. **Nothing here is needed for soundness.** A method tests its own
   parameters as it is entered and what it returns as it leaves,
   whoever calls it and through whatever (25a, T952, D373.1). 25c is
   what the compiler knows *where the call is written*: what it can
   refuse there, which tests it can call proven (for step 26), and
   where a `[ ... ]` is at a typed place.
2. **The program is closed.** Every class, role and method is known as
   it compiles: no class is made or changed as the program runs (D183),
   and `can`, `AUTOLOAD` and `@ISA` are cut. An ordinary call `$x->m`
   is today, to the resolver, a call of every method called `m`.
3. **A call through `my Shape $s` runs the method of the object's own
   class**, which may be one below `Shape`. What `Shape`'s `area`
   declares is true of the call only if every override keeps to it.

**What happens today**, each run under perl 5.42.0 (the roles perl for
a role) on the erasure, and under the compiler as it is:

| Program | perl | The compiler |
|---|---|---|
| `Shape::area returns Num`; `my Shape $s = Square->new(side => 3); my Bool $ok = $s->area;` | runs | compiles; `fault: type: $ok is Bool, and was given an Int` |
| `Shape::name returns Str`, `Square::name` with no type returning `[...]`; `my Str $l = $s->name;` | runs | `fault: type: $l is Str, and was given an ArrayRef`, at the assignment: an override with no type is held to nothing |
| `Shape::add(ArrayRef[Int] $xs)`, `Square::add(ArrayRef[Num] $xs)`; `$s->add(\@ints)` | `12` | `fault: type: the parameter $xs of Square->add is ArrayRef[Num], and was given an ArrayRef[Int]` |
| `my Shape $s = Square->new(...); say $s->side;`, `side` being `Square`'s alone | `3` | `3` |
| `$s->nope`, no class having a `nope` | dies `Can't locate object method "nope"` | refused: `no class of the program has a method called nope` |
| `Shape::scale(Num $by)`; `$s->scale("x")` | `x` | `fault: type: the parameter $by of Shape->scale is Num, and was given a Str`, the call's line |
| `my $u; $u->area` | dies `Can't call method "area" on an undefined value` | `fault: undef where an object is wanted` |
| `role Named { method name; }` | compiles | compiles |
| `role Named { method name($x); }` | `syntax error ... near ");"`: a requirement takes no signature | `expected '{' after the signature` |
| `role Named { method name            ; }`, what `method name returns Str;` would erase to | compiles | (the unerased form is refused today) |

**Q1. What a method call through a typed receiver is.** A receiver
with a type is any expression the checker has a class's or a role's
name for: a variable declared with one, read where 25a trusts it (a
file's typed variable read in a named sub is an `Any` there, D373.2,
and its call is as today); `Class->new(...)`; a call whose `returns`
names one; an element of a typed container (a `Maybe`, Q5); `$self` in
a method, which is of the class it is written in, and in a role's
method of the role, whatever class does it. A receiver of any other
type, `my Int $n; $n->value`, is left as it is, the runtime's fault.

- (a) **The type its method declares**, found from the receiver's
  type: the method `C` ends with once its roles are composed, its own,
  an inherited one or a role's; `returns T` is `T`, and no `returns`,
  or `returns Any`, is `Any`, as a sub's call is. For a role, the
  method it gives or requires (Q6). **The reader of a typed scalar
  field** is to all of this a method with no parameters that returns
  the field's type, and its writer one that takes the field's type and
  returns an `Any`; the reader of an array or a hash field gives a
  list, and has no type (T965). `$self->SUPER::m` and a `my` method's
  call, `$self->&m`, name one method exactly and have its type; a `my`
  method overrides nothing. A class method called on a class's name,
  `Shape->make(...)` (D323), names one sub exactly and is a sub's call
  by name to this; called on a class method's first parameter or on
  `__CLASS__`, it is found as the program runs and stays an `Any`
  (T967). Proven when Q3's rule holds; under `CURLY_TYPE_CHECK_ALL`
  tested at the call, its failing `internal:`. Recommended.
- (b) The declared type, and a test at every such call: no rule for
  overrides is then needed, and step 26 is promised nothing.
- (c) `Any`, as today.

**Q2. A method the receiver's type does not have.** `$s->side` of a
`my Shape $s`, `side` being `Square`'s alone: perl runs it when the
object is a `Square`.

- (a) **Refused, when the receiver's type was written**: `Shape has
  no method side`. Written: the receiver is a variable declared with
  the type, or a call whose `returns` names it, or an element of a
  container declared with it. It is what a type on a receiver is for,
  and today a misspelt method is caught only when no class at all has
  the name. The program that means it says so through a variable with
  no type, `my $any = $s; $any->side`, until 25d narrows by `isa` and
  `does`. **`$self`, and what `Class->new(...)` or `__CLASS__->new`
  gives where it stands, are never refused this** (T969): their types
  were not written, a method that calls `$self->area` for its
  subclasses to supply is ordinary Perl, and a program with no
  annotation must compile as it did. Recommended, and a judgement.
  What it costs besides: there is no type for "what I was called on",
  so a method written `returns Shape { ...; return $self }` ends a
  chain, `Square->new->scale(2)->side` being refused; such a method
  is written with no `returns`.
- (b) Left alone: an `Any`, and the runtime's fault if the object has
  none.

**Q3. An override.** The first text spoke of "a method of a class
that has the name of a method above it", and the review found five
ways a class comes by a method it did not write that sentence missed
(T964 to T966). The rule is of the class as composed:

> **For every class, and everything it is under** (each class above
> it, and each role it or one of those does, a role's own roles
> among them): **the method the class ends with, for each name that
> one declares a type for, is held to that declaration**, whoever
> wrote the method the class ends with: the class, a class above it,
> a role, a field's reader or writer. And a role's own method is held
> so to the roles it does.

- (a) **Held, as the program compiles, and a class that does not
  keep to it is refused**, the refusal naming the class, the method
  it ends with and where that came from, and the declaration it does
  not keep. *What it returns*: the declared type or one under it, by
  D366's and D377's relation unchanged (`returns Int` for `returns
  Num`; an `ArrayRef[Int]` for an `ArrayRef`, and not for an
  `ArrayRef[Num]`). A method with no `returns`, an array's or a
  hash's reader, or a writer does not keep to a declared return.
  *What it takes*: at each position where the declaration has a typed
  scalar parameter, the method has a scalar parameter of that type,
  exactly; a method with no name for it there, a slurpy across it, or
  no signature does not keep to it. Defaults, and parameters past the
  declaration's, are free. No soundness turns on the parameters, each
  method testing its own; Q4's refusals and its `[ ... ]` are then
  right whichever method runs (the table's third row, and T968).
  Where the declaration has no type, for the return or for a
  parameter, the method is free: types may be added below, never
  dropped or changed. Recommended. **The price, in full**: a class
  with no annotation stops compiling, until it says the types too,
  when a class above it or a role it does gains a `returns`, a
  parameter's type, or a type on a field with a reader or a writer
  that it overrides; and it may be a class with an empty block, the
  role over the parent being none of its writing (T964), whose only
  mend is a method of its own. No program of the tree is refused by
  it (213 overrides read, `briefs/step25c-review/f10-tree-scan/`).
- (b) Held, and an override with no `returns` takes the overridden's
  silently, tested as if written. Nothing with no annotation stops
  compiling; it can fault at its own `return` for a type written in
  another file, which is what T961 was.
- (c) No rule, and no refusal. The compiler looks at every method a
  call can reach (fact 2): its result is proven when all of them keep
  to the declared return, and tested where the call is written
  otherwise; and Q4 holds an argument only where all of them have the
  same type at its position. A class with no annotation never stops
  compiling. Whether a test is proven, and whether a `[ ... ]` is
  made with a stamp, then turn on code far from the call, and a
  `returns` on `Shape::area` promises a reader nothing of a
  `Square`'s.

**Q4. Arguments, and `new`'s pairs.**

- (a) **Held where the call is written, as a sub's called by name
  are (D373.4)**, each argument before it being one plain value: a
  plain value that cannot fit the parameter it reaches is refused,
  and a `[ ... ]` or `{ ... }` at a parameter typed `ArrayRef[T]` is
  made with its stamp (D382.1). Through a `Maybe[C]` receiver as
  through a `C` (Q5). For `Class->new(key => VALUE, ...)`, the class
  named: a pair is held while every argument before it is one plain
  value (a list among them moves every pair after it, T968) and its
  key is a word before `=>` or a string with nothing interpolated;
  the value is held to the field whose `:param` the key is, and a
  `[ ... ]` there is made with the field's stamp. A parameter or a
  field with `//=` or `||=` takes undef and false for its default's
  sake, and is refused no plain value (as 25a's are, D373.4).
  `__CLASS__->new` and `$class->new` are left as they are. By Q3 (a)
  the parameter's type is the same in every method the call can
  reach. Recommended: it is the first thing a typed program of
  classes meets (D382).
- (b) The `[ ... ]` only, and no refusals.
- (c) Neither: 25b-ii's spelling stands, a typed variable first.

**Q5. A receiver that is a `Maybe[C]`.** `my Maybe[Node] $next; ...
$next->value`.

- (a) **The call is typed as `C`'s, and undef is the fault it is
  today**, `undef where an object is wanted`. Recommended: 25d's
  narrowing is where `if (defined $next)` comes to mean something, and
  until then a refusal would have every linked list written
  `($next // die ...)->value`.
- (b) Refused, by name, until it is written through `//`.

**Q6. A role's required method.** The roles perl takes `method name;`
and no signature after it (the table's ninth row).

- (a) **`method name returns Str;`**: a return type on a requirement,
  which erases to `method name ;`, and by Q3's rule whatever meets
  the requirement in a class that does the role, the class's own
  method, an inherited one, another role's, a reader (T966), returns
  a `Str` or one under it. Two roles may require one name, and the
  method is held to both. A call through a receiver typed with the
  role is then a `Str`. No parameter types on a requirement, perl
  having nowhere to write the parameters. The oracle's own reading of
  where an annotation stands learns `returns T;` (D371): today it
  wants a brace after, and a role whose one annotation is on a
  requirement would go to perl unerased. Recommended.
- (b) A requirement has no type; a call of one through a role-typed
  receiver is an `Any`.
- (c) The roles perl patched to take a signature on a requirement:
  the referee changed for an annotation's sake. Not now.

**Q7. A sub's own type, `CodeRef` with its insides.** A sub's
reference is handed about as a container's is, so for `$f->(1)` to
have a type the value itself must say what it takes and gives: a stamp
on every sub's block, compared exactly as D377 compares a container's;
and a spelling, `CodeRef[Int, Str => Bool]`, where the parser has one
type in a type's brackets. A sub already tests its own parameters and
what it returns.

- (a) **Not in 25c.** `CodeRef` says a value is a sub and nothing
  more, and `$f->(...)` is an `Any`. Recommended: it is machinery in
  the runtime and the parser both, for what no program of the tree
  has yet asked; proposed on its own when one does. Cutting is always
  allowed here.
- (b) In, as a second part, 25c-ii, proposed in full after the first.

**Q8. How it is cut and held.** One part under Q7 (a). Under
`CURLY_TYPE_CHECK_ALL` every call the checker typed is tested where it
is written, which is how a hole in Q3's rule would show, as
`internal:`. The knob shows nothing of a wrong refusal or a wrong
stamp, so Q3's rule is held by a table of its own, generated: who
gives the class its method (itself, a parent, a role, a role's role,
a reader, a writer) against who declares the type it is held to (the
same six, and a requirement), each program either refused or run the
same as perl under the knob. Each rule broken on purpose; the build
reviewed by a reader told to use the knob. The runtime does not
change, so the suite under gcc, clang and the sanitizers is run once,
at the end.

**How it moves the documents.** The census: not at all. `SURFACE.md`:
the Later row of 25c becomes In, but a sub's own type, which stays
Later (Q7). `DIFFERENCES.md`: nothing a Perl programmer notices; the
decisions join those that say nothing. `LANGUAGE.md`: "Types" gains
methods. The erasure: `returns T` on a requirement is blanked as any
`returns` is.

**Left alone**: narrowing (25d); a call through a receiver with no
type, which is every call of a program with no annotation; `returns`
as one value (D368); the count of a method's arguments, a fault as it
is.

**What the review changed** (`briefs/step25c-review/FINDINGS.md`). No
recommendation moved; the rules under them did. Q3 was a rule of "a
method of a class that has the name of one above it", and a class
comes by methods it did not write: a role's over an inherited one, a
role's over its own role's, a reader, a writer, and a requirement met
by a parent's method or another role's (T964 to T966). It is now a
rule of the class as composed, and its price is said in full. Q1's
"a reader of a typed field has the field's type" was false of an
array's and a hash's, and of a reader overridden (T965); its class
methods were exact only when called on a class's name (T967). Q4's
pairs of `new` were held wherever they stood, and a list before one
moves it; its `//=` fields were refused their undef (T968). Q2's
"written" was not defined, and a build that refused whatever Q1 typed
would have refused `Shape->new->side if $debug;` in a program with no
annotation (T969). "One for one" is defined. All ten rows of the
table were rerun and stood. What the review tried and could not
break: each method still tests its own, writers too; a typed scalar
field is of its type by the time a reader can run; `SUPER::`, `->&m`
and `Class->new` are exact; a `:param`'s name is one in a chain, so
`new`'s pairs keyed in the class named are right; Q5 and Q7.

#### 25d: narrowing by flow (built 2026-12-04, D391 to D398)

**As built**: as agreed, and D398 for what the decisions left. Nothing
in the runtime. `types.ts` threads through its reading of each
function the variables a test has narrowed (`Ctx.narrow`): `factsOf`
says from the tree what a test says of each variable when it is true
and when it is false (D393); `walkBody` reads a block's statements in
order, dropping a variable at the first statement that has a write of
it (`writesIn`, a read of every node under the statement) and adding
what a guard or a `//=` says for the statements after (D394, D395);
`region` gives an arm of `?:` and the right side of `&&` and `||` what
their test says, less what they write. A variable that anything but
its own function's statements writes is in `foreign`, found by one
reading of the program before the rest, and is never narrowed (D391).
A narrowed read is put among 25c's proven tests of an expression, so
the generator holds it where it stands under `CURLY_TYPE_CHECK_ALL`
with nothing new. The typed loop over input is the type pass's
`lineLoops` and one test in the generator's `while` (D396).

Tests t/9800 to t/9809 (annotated programs perl referees through the
erasure), t/9830 on (the refusals), t/9880 on (the faults), and t/9900
on D397's table: 90 rows, each region against where a write stands,
each test, each of D368's writes, every one a program whose read is
narrowed, held to perl under the knob, or one whose read is not,
refused; all from `briefs/step25d-tests.py`. Four more unit tests; 54
breakages (`briefs/step25d-mutations.py`). No golden test written
before the step changed, an annotated one among them: none that
compiled is refused. The census did not move.

**The review of the build** (`briefs/step25d/build-review/`): no hole.
No wrong output, no `internal:` under the knob, and no program that
compiled before the step is refused after it (all 4,139 of the tree's
through the compiler before and after: 2,113 the same C, 2,023 the
same refusal, 3 annotated ones other C that prints the same). About
15,000 programs drawn at random, a test by a region by a write by
where the read stands, each that compiles run twelve ways under the
knob; every guard and nineteen look-alikes, of which only the guards
compile; fifteen kinds of writer that are not the function's own
statements, all refused; and its generators seen to go red on copies
with a rule taken out, eleven of twelve (the twelfth, the last filter
of `factsOf`, is belt and braces over D398.1). Two gaps in what a
reader is told, neither in what a program does. A field tested and
then read was refused in 25a's words with nothing of why: its refusal
now says a field is narrowed by no test and what to write (D398.6).
And D394 has `exit` among what a guard leaves by, where `defined $m or
exit 3;` is refused by the parser, as it was before the step: left,
said in D398.9, and put to Stevan. Noted and left: under the knob a
narrowed read that is an item of a list has no test of its own
(D398.8); `defined $m || die ...;` is refused as a statement that only
has a value, an older refusal; a variable captured and tested in a
closure is refused with no word of why (D398.7).


**Answered** (Stevan, 2026-12-04, each question put to him in turn):
(a) to all six, as the review amended them, and "Build it now". Q1 is
D391, Q2 D392, Q3 D393, Q4 D394, Q5 D395, Q6 D396, Q7 D397. The
proposal as it was put:

*Nothing here gives a Perl program a new meaning, and a program with no
annotation compiles as it did and prints what it printed. The runtime
does not change. Seven questions, each with options and a
recommendation. **Reviewed adversarially the same day
(`briefs/step25d-review/`, T970 to T975): the first text had five
holes, all of one kind, a rule that reasoned about what runs before
what inside a test or an expression. The text below is as amended and
reasons about none: "What the review changed" at its end has the
account.** The Size line was not held to the workbench's `MODELS.md`,
which the session could not read. Size, by my reading: medium, in the
type pass, with one more use in the generator of 25c's test of an
expression; the risk is not its size but that a narrowing is a claim
about time, made by a pass that reads a tree.*

**What it is for.** Each part of step 25 left a line that reads "until
25d": a `Maybe[T]` read is no `T` inside its own `if (defined ...)`
(D369); a typed loop over input cannot be written; a `Maybe[C]`
receiver is a fault at undef and nothing sooner (D387); and a method
the receiver's type has not goes through a variable with no type
(D384). An element of a typed container stays as D376 has it: taken
into a `my`, it is a variable, and narrowed as one.

**The facts everything turns on.**

1. **A typed scalar variable is written only where the source names
   it** (25a: D368's list of writes, and `\$x` of one refused, D370).
   So whether anything writes `$m` between a test and a read is
   answerable from the tree, for a variable, as it is not for an
   element or for a field through `$self`.
2. **But "where the source names it" may be another sub.** A named
   sub or a closure can write a variable of the scope it is in, and a
   call between the test and the read runs it (the table's rows 4
   and 5).
3. **The tree has no flow form (D6)**, and gains none here: a
   narrowing is a region of the tree, a block, an arm, the right side
   of `&&`, in which a variable has a narrower type, and the rule says
   where the region ends.
4. **Nothing here is needed for soundness, and all of it is a claim.**
   A read the checker calls a `T` because of a test is tested under
   `CURLY_TYPE_CHECK_ALL`, where its failing is `internal:`; step 26
   takes the test away.
5. **No order inside an expression is reasoned about** (the review's
   rule, T970 to T972). A test, an arm, a statement either has a write
   of the variable somewhere in it or has none, and only what has none
   is narrowed, with two exceptions that the tree shows whole: the
   right side of a plain assignment to the variable, and `defined` of
   an assignment to it.

**What happens today**, each run under perl 5.42.0 on the erasure and
under the compiler as it is:

| Program (after `use v5.42;`) | perl | The compiler |
|---|---|---|
| `my Maybe[Int] $m = 3; if (defined $m) { my Int $n = $m; say $n; }` | `3` | refused: `$n is Int, and this is a Maybe[Int]: it may be undef` |
| `while (my Str $line = <STDIN>) { print "[$line]"; }`, given `x`, a newline and `0` | `[x` `][0]`: perl tests the line for defined, not for true | refused: `$line is Str, and this is a Maybe[Str]` |
| the same with `my Maybe[Str] $line` | the same | the same as perl |
| `my Maybe[Int] $m = 3; sub clear() { $m = undef; } if (defined $m) { clear(); say defined($m) ? "still" : "gone"; }` | `gone` | `gone` |
| the same with `my $clear = sub { $m = undef; };` and `$clear->()` | `gone` | `gone` |
| a field, `if (defined $next) { $self->clear; return defined($next) ? "still" : "gone"; }`, `clear` setting it undef | `gone` | `gone` |
| `sub first(Maybe[Int] $n) returns Int { return 0 unless defined $n; return $n; }` | `4`, `0` | refused: `what first returns is Int, and this is a Maybe[Int]` |
| `my Maybe[Int] $m = 0; my Int $n = $m ? $m : 7; my Int $k = defined $m ? $m : 7;` | `7 0`: a defined value may be false | refused at `$n` |
| `my Maybe[Int] $m; $m //= 5; my Int $n = $m;` | `5` | refused at `$n` |
| `my Shape $s = Square->new; if ($s isa Square) { say $s->side; }` | `2` | refused: `Shape has no method side` (D384) |
| `my Maybe[Int] $m = 1; my Int $t = 0; while (defined $m) { $t += $m; $m = $m < 3 ? $m + 1 : undef; }` | `6` | refused: `$m is Maybe[Int], and this is a Maybe[Num]`, `$m + 1` being no `Int` while `$m` may be undef |

**Q1. What is narrowed.**

- (a) **A scalar variable declared with a type, every write of which
  is in the statements of the function that declares it.** A `my`, a
  parameter, a loop's variable (which nothing writes: `for my
  Maybe[Int] $v (@a) { next unless defined $v; ... }`); read in the
  sub it is declared in, or in the file's own statements for a
  file's. A write is every place 25a tests the variable after (D368)
  and `undef $v`, with no list of its own to fall short. A write
  inside a sub, a closure, a method, a signature's default, an
  `ADJUST` or a field's initialiser written among those statements is
  not in them (T973): a variable with one is never narrowed,
  anywhere, and its refusal says so. The block of a `map`, a `grep`
  or a `sort` runs where it stands and is part of its statement. So
  no call can end a narrowing, and the rule of where one ends (Q4)
  reads one function. A variable is its declaration, not its name: an
  inner `my $m` is another. Recommended. A variable with no type is
  never narrowed: `if ($x isa Shape)` of a `my $x` is as it was, and
  a program with no annotation compiles as it did.
- (b) Those, and one a sub writes, its narrowing ended by any call,
  of anything. More programs compile; "any call" is every method call,
  `say` of an object with nothing to run excepted, and the rule has to
  know which builtins call back.
- (c) Fields too (Q2).

**Q2. A field, read in a method.** The table's sixth row: any method
called between the test and the read may write it, and so may a
closure made earlier.

- (a) **Not narrowed.** `my $n = $next;` and the test is of `$n`:
  one line, and what the method then holds cannot change under it.
  Recommended. D387 stands as it is, so `defined($next) ?
  $next->total : 0` keeps working, its call typed and undef a fault.
- (b) Narrowed until the next call of anything, or a write of it.
  The linked list reads better; the rule is Q1 (b)'s.

**Q3. Which tests narrow, and to what.** A test narrows a variable
only if the whole test has no write of it (T970), `defined($v = E)`
apart. Each test says what is so when it is true and what when it is
false, read from the tree as the parser has it:

- `defined $v`, `defined($v)`: true, a `Maybe[T]` is a `T`.
- `defined($v = E)`, `defined(my T $v = E)`: the same, the write
  being done before the test is made; it is the queue's loop, `while
  (defined(my Maybe[Int] $x = shift @q))`. No other write of `$v` in
  the test.
- `$v isa C`, `$v does R`: true, the variable is a `C`, or of `R`,
  **when that is under the variable's own type**: a class below its
  class, a class that does its role, a role that does its role. Of
  anything else the test narrows nothing and is as it was; there is
  no type that is two things at once.
- `$v` alone, of a `Maybe` of a class, a role, `ArrayRef`, `HashRef`
  or `CodeRef` (with their insides or without): true, it is defined,
  those being true whenever they are defined. Not of a `Maybe` of
  `Int`, `Num`, `Str` or `Bool` (the table's eighth row).
- `!A`, `not A`: true and false change places.
- `A && B`, `A and B`: true, what `A` and `B` each say when true, and
  `B` is read with what `A` says when true; false, nothing.
- `A || B`, `A or B`: false, what each says when false, and `B` is
  read with what `A` says when false; true, nothing.

- (a) **All of those.** Recommended.
- (b) `defined` alone: the smallest step, and D384's respelling waits.

**Q4. Where a narrowing holds, and where it ends.** The regions,
each named, and nothing that is not here is one:

- **A block**: of `if (T)` and `unless (T)`, for the test true or
  false; of each `elsif`, for its own test true and every test before
  it false; the `else`, for every test false. A test of the chain
  that has a write of the variable narrows nothing and ends what the
  tests before it gave the arms after it (T970). The block of `while
  (T)`, and of `until (T)` for the test false, each time round.
- **One statement**: `STATEMENT if T;`, `unless`, `while`, `until`.
- **An expression**: an arm of `?:`; the right side of `&&`, `||`,
  `and`, `or`.
- **The rest of a block after a guard**, a statement that leaves when
  the test fails, in exactly these shapes: `LEAVE unless T;`, `LEAVE
  if T;` (for `T` false), `T or LEAVE;`, `T and LEAVE;` (for `T`
  false), and `if (T) { ...; LEAVE; }` with no `elsif` and no `else`
  (for `T` false), where `LEAVE` is a `return`, a `die`, a `next`, a
  `last` or an `exit` with no modifier of its own, and in the last
  shape the block's last statement (T974). The table's seventh row.
- **Not**: the block of `do { } while` or `do { } until`, which runs
  before its test; any part of a `for (;;)`.

Where it ends, in a block or the rest of one: statements before the
first that has a write of the variable anywhere in it, a loop or a
branch inside it counted whole, are narrowed; that statement and
everything after it are not. **One exception**: a statement that is
exactly `$v = E;` or `$v OP= E;`, with no modifier, `E` having no
write of `$v`, reads `E` narrowed, and ends the narrowing after it
(T972). So the table's last row compiles: `$t += $m` and then `$m =
$m < 3 ? $m + 1 : undef;`, and the next turn of the loop is the test
again. A region that is one statement is narrowed by the same rule,
and one that is an expression only if it has no write of the variable
at all (T971). The target of a write has the variable's declared type
wherever it stands, so `$m = undef` inside a narrowed region is the
assignment it was. A narrowing does not go into a sub written in the
region: a closure runs later.

- (a) **As above.** Recommended.
- (b) Blocks, statements and expressions only, no "rest of the
  block": `return unless defined $v;` then needs `my Int $n = $v //
  die;`. One rule fewer, and the commonest guard in Perl unserved.
- (c) A region ends only where a write is reached, branch by branch:
  a real flow analysis, which D6 put off.

**Q5. What a write does to the variable's type.** `$m //= 5;` and
then `my Int $n = $m;` (the table's ninth row); `$m = 5;` likewise.

- (a) **`$v //= E;`, a statement with no modifier, narrows `$v` for
  the rest of the block when `E`'s type is under `T`**, as a guard
  does: a literal, a typed variable, a call that `returns` it.
  Nothing else: `$m = 5;` leaves `$m` a `Maybe[Int]`. Not when `E` is
  an `Any`, a call of a sub with no `returns` or an element of a hash
  with no type, which may be undef and whose store 25a tests against
  `Maybe[T]`, where undef passes (T975); such a default is written
  `$v //= E // 0`, or taken out with `//` where it is read.
  Recommended: `//=` is a test and a default in one, and the idiom of
  an optional parameter.
- (b) The same, and of any `E`, the store tested against `T`:
  `$port //= $config{port};` then narrows. But `$m //= f();` of an
  `f` that gives undef compiles and runs today, the variable left
  undef as its type allows, and would fault: an annotated program
  that works, stopped by a narrowing it did not ask for.
- (c) Every assignment narrows to what was assigned. The honest
  general rule, and a second mechanism beside the tests.
- (d) Neither.

**Q6. A typed loop over input.** `while (my Str $line = <STDIN>)`:
perl tests the assignment for defined (the table's second row), so in
the body the line is a `Str`. But at the end of input the variable
holds undef, declared `Str`, and 25a tests a variable after each
store.

- (a) **`while (my T $v = <H>)` is the loop it reads as**: the
  variable is a `T` in the body, tested there each time round, and
  the store that ends the loop is not tested, the variable going out
  of scope with the loop and nothing able to read it: a closure made
  in the body holds that turn's line, and none sees the undef that
  ends the loop (the review ran each, perl and the compiler alike).
  The same for `while (defined(my T $v = <H>))`. Only of a `my` in
  the test of a `while`, and only of a read of a line, `<STDIN>`,
  `<$fh>`: perl adds no `defined` for `shift`, and `while (my $x =
  shift @q)` ends at a `"0"`. Recommended: it is 25d's first program
  (D369).
- (b) No special form: `while (defined(my Maybe[Str] $line = <STDIN>))`
  and Q3's `defined($v = E)` narrows it in the body. Nothing new;
  every such loop says `Maybe` for a value the body never sees
  undef.

**Q7. How it is cut and held.** One part. **Every read the checker
narrowed is tested where it stands** under `CURLY_TYPE_CHECK_ALL`,
against the narrowed type, its failing `internal:` (fact 4): the
generator's test of an expression, as 25c tests a typed call, so that
a narrowing that outlives a write shows the first time a test runs
through it, whether or not the value reaches a typed place. A
generated table, as D385 had: each test of Q3 against each region of
Q4 against each of D368's writes and where it stands, in the test, in
an `elsif`'s test, before the read, after it, in the same statement,
in a nested loop, in a `map`'s block, in a closure, in a named sub, a
signature's default, an `ADJUST`; each program refused, or run the
same as perl under the knob. **No annotated program that compiles
today is refused**: a narrowed type is under the declared one, and a
write's target keeps the declared one; held by compiling every
annotated file of the tree before and after. Each rule broken on
purpose; the build reviewed by a reader told to use the knob.

**How it moves the documents.** The census: not at all. `SURFACE.md`:
the Later row of 25d becomes In. `DIFFERENCES.md`: nothing a Perl
programmer notices; the decisions join those that say nothing.
`LANGUAGE.md`: "Types" gains narrowing, and loses each "until this is
built" it has. Messages: the refusal of a `Maybe[T]` at a `T` is
25a's, and of a variable that a sub writes it adds that no test
narrows it, and why; it looks for no test.

**Left alone**: an element, `if (defined $a[0])` (a container is
written through any reference); a field, by Q2 (a); a variable with
no type; narrowing by `ref($v) eq "ARRAY"` or by a comparison; a
type that is two things, a class and a role it was tested for; a
sub's own type (D389).

**What the review changed** (`briefs/step25d-review/FINDINGS.md`). No
recommendation moved; every rule under them was rewritten. The first
text ended a narrowing "at the first statement of the region that has
a write", and a test is not in its region: `if (defined $m &&
!defined($m = undef))` (T970); an arm of `?:` has no statement at all
(T971); and its reason for the table's last row, "the write being the
statement's own last act", was no rule and false of `$m = keep($m =
undef, $m);` (T972). Q1's "no sub has a write of it in its body"
missed a signature's default, a method, an `ADJUST` and a field's
initialiser (T973). Q4's guard, "a block that ends in one of those",
took an `elsif`'s arm and a `return ... if $quiet;` (T974), and its
loops did not say that `do { } while` runs first or that `until`
narrows by the test false. Q5's "when `E` is no `Maybe`" let an `Any`
through (T975). Its list of writes was shorter than 25a's, and is now
25a's by reference. `does` gave "of both", a type the checker has
not: cut. And thirteen places where two builders would have built
differently are each said. All eleven rows of the table were rerun
and stood. What the review could not break: fact 1, every write 25a
finds and every alias (50 programs, nothing writes a typed scalar
without naming it); Q6, a closure in the loop's body never seeing the
undef that ends it; a narrowing made before a loop that writes ending
at the loop; `isa`.

#### 26: types put to work, the proposal (2026-12-05, rewritten the same day; amended after its review, 2026-12-07)

*Nothing here gives a Perl program a new meaning: every program prints
what it printed and faults where it faulted, with the same words. What
changes is that a test the checker has proved costs nothing as a program
runs, unless `CURLY_TYPE_CHECK_ALL` asks for it. Three questions, each
with options and a recommendation. **Reviewed adversarially on
2026-12-07 (`briefs/step26-review/`, T1001)**: no program printed what
perl does not. One way out of a sub, a match or a readline where a list
is wanted, would have run on where it faults today, and two wordings
read two ways. The text below is as amended; "What the review changed"
at its end has the account. The Size line was not held to the workbench's `MODELS.md`, which this
session cannot read. Size, by my reading: small. The generator writes
each proven test behind the knob; the type pass says which `returns`
tests are proven; nothing in the runtime changes.*

*This is the first part of the outline above, and the smallest. A first
text, written the same morning, also had the generator do `+ - * %` and
the comparisons in place on two operands the checker had proved `Int`.
Measured on real code it was not a matter of types: the same operators
done in place on whatever the tags say, with no proof, gain as much and
help every program. That is now step 22e. "What the first text was" at
the end has the account.*

**What it is for.** Types cost time and give none back.

- **A program with no annotation pays nothing measurable in time for
  step 25**, and some memory. The tree before step 25 (`a81667e0`)
  against it as it is, each of `bench/`'s 23 programs at its largest
  size (`briefs/step26/step25-cost.py`): a geometric mean of -0.6%,
  each program between -10% and +6%, which is this machine's noise.
  `rt_array` went from 80 bytes to 96 (`holds`, `holds_how`,
  `holds_of`, D374), and the peak memory of `array` rose 11% and of
  `trees` 9%.
- **Real typed code is slower than the same code untyped, by 0% to
  18%.** The type review (`briefs/step26-evidence/`) annotated
  grey-static's ports. `grey-executor`'s
  classes are `grey-flow`'s line for line, and `grey-vector`'s are
  `grey-matrix`'s, so `bench/`'s six `grey-*` benchmarks can be made
  again with the annotated classes and the same scenarios
  (`briefs/step26/ports.py`). Each prints what the untyped one prints,
  and what perl prints of its erasure. At the largest size, the least
  of 9 runs, gcc:

| | flow | flow-depth | flow-fanin | mlp | stream | xor |
|---|---|---|---|---|---|---|
| typed, as the tree is | 1.06x | 1.11x | 1.07x | 1.08x | 0.97x | 1.18x |
| typed, proven tests behind the knob (Q1) | 1.07x | 1.08x | 1.02x | 1.05x | 0.98x | 1.16x |

- **What a typed program spends it on**, counted by a copy of the
  runtime with counters (`ports.py --count`), at the middle size. In
  `grey-flow`, 1,625,381 proven tests, each a call that returns at
  once; 973,359 tests that test (581,630 of a parameter as its sub is
  entered, 391,691 of a typed `my` given an `Any`, 38 of a field); and
  155,774 `returns` tests; against 576,000 numeric operations in all.
  In `grey-xor`, 1,327,996, 1,155,013 (636,325 of a parameter) and
  977,425. In `grey-stream`, 160,041 proven, 35 that test, and 544,032
  `returns`.

So most of what types cost is tests, and between a quarter and three
fifths of those are proven and still made (23% in `grey-stream`, 38% in
`grey-xor`, 59% in `grey-flow`). This step takes those away, and the
`returns` tests that a type pass can prove where a scalar is wanted.
What is left is mostly the parameter's test in `grey-flow` and
`grey-xor` (Q3), and in `grey-stream` its `returns` tests where a list
is wanted, if it has any.

**The facts it turns on.**

1. **A proven test is a call that does nothing**, unless the knob is
   set: `rt_type_test(..., 1)` returns at once without
   `CURLY_TYPE_CHECK_ALL` (`runtime/type.c`). The program's C is
   compiled at `-O0` and the runtime is another object, so the call is
   made. The type review counted 694 such call sites in its five ports.
2. **A `returns` test is never proven**: `rt_type_returned` has no flag.
   It tests two things. Where a list is wanted, it tests that one value
   came back, not none and not two (T943, T951). And it tests that
   value's type. Where a list is wanted, an expression's values are not
   its type where a scalar is: a match gives its captures or nothing,
   and `/g` gives strings (T1001). The type pass already reads
   every way out of a `returns` sub (D368, T951): each `return`'s
   expression, and a last statement that is an expression. It refuses
   one not under the returned type, and leaves an `Any` to the runtime.
3. **The knob is what makes a claim of the checker's safe to keep**:
   `t/knobs.sh` sets it for every golden test, and a proven test that
   fails under it is `internal:` (D368). That stays as it is.
4. **Nothing here acts on a claim.** A proven test that is not made
   changes nothing a program does when the claim is true. When the
   claim is false, the program does what it did before step 25: each
   operator still tests its operands' tags and faults by name. The worst
   a false claim does is a fault later and elsewhere, never a wrong
   answer.

**Q1. The tests the checker proved.**

- (a) **Each is written behind `if (__builtin_expect(cx->type_all,
  0))`**, so that without the knob no call is made and with it every one
  is. The runtime keeps its `proven` argument, for the `internal:`
  words. A `for my T $i (A .. B)` that the generator counts binds
  `rt_int` of its counter, and the variable cannot be written (`$i is
  its loop's variable, and read-only`), so its binding's test is
  proven too, **when `Int` is under `T`**. `for my Bool $i (1 .. 2)`
  stays tested, and faults as it does today.
- (b) Not written at all. The knob then tests nothing the checker
  proved, and its check of the checker goes.

**Recommended: (a).** It is `types.ts`'s own promise ("Step 26 takes
the proven ones away") without losing what makes the claims safe.

**Q2. A `returns` test.**

- (a) **Proven when every way out of the sub is one the type pass reads,
  and of a type under the returned one.** The ways out it reads are a
  `return` with a value, and a last statement that is an expression
  statement (in the tree, a `do` that is not `novalue`). A sub whose last
  statement is anything else is not proven. That covers one that can
  reach its end, and one whose last statement is a call statement such
  as `say "hi"`, which perl takes as an expression and the type pass
  never reads. So is a sub with a way out of type `Any`. **A proven test
  is skipped only where a scalar or nothing is wanted**: it is written
  `if (__builtin_expect(cx->type_all || want == RT_LIST, 0))`, so where
  a list is wanted it is made as now, count and type (fact 2, T1001).
  `rt_type_returned` gains `proven`. Where a scalar is wanted and the
  knob is set, a proven test that fails is `internal:`. Where a list is
  wanted, a failure is today's fault, with today's words, since nothing
  was proven there.
- (b) As now: every `returns` test made.
- (c) As (a), and where a list is wanted the count tested but not the
  type. That is less to make, but it is a second rule. And the type
  there is not what the type pass read (`/g`).

**Recommended: (a).** It is the same rule as a typed place's (D368),
read off what the type pass already reads, and only where what it read
is what runs. Not measured on its own: which tests it proves needs the
rule built. The review's prototype of the first wording proved 175 of
the 285 `returns` sites in the type review's five ports, all of which
printed their expected output. The counts above bound it: `grey-stream`
makes three `returns` tests for every proven test of a place.

**Q3. The rest of step 26's outline**, and the parts measured since.

- (a) **This step is Q1 and Q2, and the rest is outlined as parts of
  its own**, each proposed with its own measurement:
  - **26b, a parameter tested at a call that proves it.** It is the
    largest share of what types cost real code: 60% of `grey-flow`'s
    and 55% of `grey-xor`'s tests that test. It needs a second way into
    a typed sub, for a call whose arguments the checker has proved.
    That is machinery, and for a method it meets D385's overrides.
  - **26c, the refusals.** They are few, since `Str` holds numbers and
    `Maybe` undef: D15's numeric faults cannot be refused from a type.
    What a type does prove is a class's or a reference's type where a
    number or a string is wanted, which faults today, and D18's fault
    needs a sub's own type (D389). The type review's F7 is the reason to
    refuse nothing a perl caller's value could reach.
  - **26d, an `Int` held in a C integer** (D367's promise). Step 22e
    takes most of what it was for (written by hand, `arith`'s loop ran
    at 0.05x of the untyped program, where 22e gives 0.37x). It needs
    to know that no sub, closure or reference reads the variable while
    it is held.
  - **D328 revisited**, its numbers taken again. Step 25 made each block
    16 bytes larger, and nothing here touches the collector.
- (b) As (a), with 26c cut: a handful of refusals for a proposal's and
  a review's cost.

**Recommended: (a)**, 26b first. Weigh 26c when it is proposed, and cut
it then if it is as small as it looks. **The type review's own
candidates** (its Part G: the messages, `--erase`'s lost output, a union,
"returns nothing", a function type) are proposals of their own. None of
them blocks this one: nothing here depends on what a type means beyond
its tag (D367), and a union or a `Void` would leave Q1's and Q2's
proofs as they are.

**How the build would be held.**

- **The type review's harness, rerun after the build**: its five ports'
  `CURLY_TYPE_CHECK_ALL` clean; its 37 mutants no worse (none that was
  refused or faulted runs to the end); its `proven-tests.txt` taken
  again, with the proven column now written behind the knob and fewer
  `returns` tests made.
- **Golden tests from a table** (`briefs/step26-tests.py`): each way out
  of a `returns` sub (a `return`, a last expression, a last call
  statement, an end that can be reached, a way out of type `Any`, a
  narrowed read, a match, a `/g` match and a readline), proven or not,
  each called where a scalar, a list and nothing is wanted, and run
  under the knob and without. The expected output comes from perl
  through the erasure. The review's programs are among them
  (`briefs/step26-review/f1-match/`, `f2-last-call/`, `f3-loop/`). Each proven test is held where it stands by the knob.
  Numbered from t/10000, the first five-digit names; the build checks
  that the harness and `t/checks.py` take them in order.
- **Breakages** (`briefs/step26-mutations.py`), each made to go red: a
  proven test written with no `if` and no call (the knob no longer sees
  it); Q2's rule proving a sub with a way out of type `Any` (the knob
  must stop it with `internal:`); Q2's guard without its `want ==
  RT_LIST` (T1001's programs must then run on, and go red); a last call
  statement read as a way out; a counted loop's binding proven in a loop
  the generator does not count, or of a type `Int` is not under.
- **`bench/` gains the typed `grey-*` benchmarks**, from the review's
  directory (`briefs/step26-evidence/`). `tools/grey-bench.py` would take an annotated
  example's classes, and `tools/bench.py` would give perl the erasure of
  a file with an annotation. **`curlyc --erase` is fixed first** (the
  review's Part F: into a pipe it can lose what is past 64 KiB), since
  the erased `grey-*` files are 30 to 46 KiB already.
- The census, `DIFFERENCES.md`, `SURFACE.md` and `LANGUAGE.md` do not
  move: nothing a program does changes.

**What the first text was.** It had five questions more:
1. `+ - * %`, unary minus, the comparisons, `++`, `--` and `OP=` done in
   place on two operands the checker had proved `Int`;
2. the tags tested always in each such helper;
3. the rule applied in programs with no annotation;
4. a counted loop's untyped variable an `Int`;
5. the outline's rest.

Measured on the two benchmarks it had typed by hand, it was 3x
(`arith`) and 2x (`calls`) under gcc. The type review then asked for the
payoff to be measured on real code, and two things came of it:
- the ports' arithmetic is a small share of their time, and their tests
  a large one;
- a helper that tests both tags always, which was the first text's
  recommendation, does the same work as one that falls back to the
  runtime's operator when a tag is not an Int, and that one needs no
  proof.

Done that way, with no type at all, untyped `arith` ran at 0.37x and
untyped `calls` at 0.41x, against 0.31x and 0.45x for the typed programs
on the proof (`briefs/step22e/measure.py`, part 2). Under clang the
proof-free version was the faster of the two on both. So that part is
step 22e. The first text's questions 2 to 4 existed only because the
generator acted on a claim, and they went with it.

**What the review changed** (`briefs/step26-review/`, 2026-12-07). The
reader built Q1 and Q2 as first worded into a copy of the compiler, and
ran it against perl on the erasure.
- **No program printed what perl does not.** Q1 changes nothing a
  program does, since a proven test already returns at once without the
  knob. Nothing writes a counted loop's variable, and sixty builtins and
  operators as a way out held their types.
- **One change from today, in Q2** (T1001). A `returns` test also holds
  the count where a list is wanted. There, a match gives its captures or
  nothing, and `/g` gives strings. So `sub has_x($s) returns Bool {
  return $s =~ /x/ }` in a `map` faults today (`gave back nothing`), and
  would have run on, printing what perl prints. In another program the
  fault would have moved to the next line. Fact 2 now says what the test
  holds, and Q2 skips a proven test only where a scalar or nothing is
  wanted.
- **Two wordings read two ways.** "Its last statement is a `return` or
  an expression" took in `say "hi"`, which is a call statement in the
  tree and no way out the type pass reads. Q2 now names the kinds. A
  counted loop's binding was proven whatever its type; Q1 now asks that
  `Int` be under it.
- **One claim was false.** "The parameter's test is most of what is
  left" is not so of `grey-stream`, whose tests that remain are
  `returns` tests. The text now says so.
- Every count in the text reproduced exactly. The timings moved by tens
  of percent between runs, and the text's table does not show Q1 gaining
  more than that noise. That is why its case rests on the counts, not on
  the timings.

Once types, classes and modules are in, **revisit D328**: an allocator
of the runtime's own, which `docs/briefs/fanin/` measured and Stevan
put off until then; its numbers to be taken again, not reused.

### 27, 28. Roles; the metaobject protocol

Referee: to be decided. Size: large, twice.

To be proposed; exceptions to D2. One option to weigh: roles that
erase by being flattened into the classes that use them, which is
what composing a role means, and which would keep perl as their
oracle. **Roles are to be taken up at step 17 instead** (Stevan,
2026-11-25: see there), refereed by a perl with Stevan's roles (D181),
and with them the core of the object system, bootstrapped in the
runtime (D182), so what is left of 27 is what step 17 doesn't take.
**Step 28, the metaobject protocol, is an API onto that core** (D183):
`stevan/p5-MOP`'s API the starting point, adapted; introspection while
the program runs; no change to a class while it runs, and wrapping
or replacing a method a compile-time feature if at all; a class made
while the program runs only if it costs a declared class nothing, and
doubtful even then. These are Stevan's thoughts for now, and the
protocol may go another way.

### 29. Concurrency

Referee: a model of the schedule. Size: large, several steps.

To be proposed; an exception to D2. D28 is the only commitment so far.
The workbench's determinism rules apply in full: a seeded scheduler, a
virtual clock, record and replay. D13 is revisited here.

**Curly calling Perl** (D343, Stevan, 2026-12-02): discouraged, and for
most programs pointless; concurrency may be the one reason for it. If it
comes, it comes here, as **a perl interpreter on an OS thread of its own,
an actor**: a small shim (the embedding API, `perl_alloc`,
`perl_construct`, `perl_parse`, `call_sv`) owns the interpreter, and
Curly sends it requests over a channel and waits for the replies, values
copied each way and never shared, nothing of perl's internals touched,
perl never on two threads. A call to it is outside input, as a file is,
for the determinism rules; whether the bridge's calls erase to direct
calls, so that perl referees such a program, is the proposal's to say.
**Acme::Parataxis** (`briefs/interop/`) runs fibers in one perl
interpreter by swapping its stacks and pads, on stacks of their own with
an assembly switch: a reference for this step's own runtime if it chooses
stackful coroutines (a stack mapped behind a guard page, a switch with no
system call; here the collector already walks an explicit chain of frames),
and not a technique for the bridge, which would depend on perl's
internals holding still.

### 30. Tooling

The runtime cached between compiles, tests in parallel, the guide's
code checked, a decision browser (`tools/decisions/` in the workbench).

## Proposals

Waiting: **step 5**, written out above with its four questions. D1
to D51 are agreed.

### A sub or a method with no signature (agreed, D105; named subs built)

*Proposed 2026-11-26, at Stevan's asking, after a look at his
`stevan/grey-static`: 259 of the subs and methods in the parts of it
he wants to run have no signature, 224 of them methods like `method
size { scalar(@items) }`. It moves a row of `SURFACE.md` from Cut to
In, so it is a proposal, with questions. **Answered the same day: Q1
(a) and Q2 (a), which is D105. Named subs are built; anonymous subs
are step 14's and methods step 17's.***

**What is refused today.** `sub f { ... }` and, at step 17, `method m
{ ... }`: D17 has "`@_` is refused; a sub has a signature", D72 "a
signature always", and `SURFACE.md` cuts both rows. The reason was
`@_`, and the rule was written wider than its reason.

**What perl does**, each run under 5.42.0 on 2026-11-26:

| Program | perl prints |
|---|---|
| `sub f { return 7 } say f(1, 2, 3);` | `7`, in silence |
| `sub f() { return 7 } say f(1);` | dies: `Too many arguments for subroutine 'main::f' (got 1; expected 0)` |
| `my $n = 0; sub f { return 1 } f($n++, $n++); say $n;` | `2`: the arguments are worked out |
| `my $f = sub { 3 }; say $f->(1, 2);` | `3` |
| `my $f = sub () { 3 }; say $f->(1);` | dies: `Too many arguments` |
| `class P { method m { 5 } } say P->new->m(1, 2);` | `5` |
| `class P { method z () { 6 } } say P->new->z(1);` | dies: `Too many arguments` |
| `my @a = (1); sub f { 1 } f(@a[3, 4]); say scalar(@a);` | `5`: a slice past the end among the arguments makes the elements, as T161 |
| `my @a = (1); sub f { 1 } f($a[5]); say scalar(@a);` | `1` |

So to perl a sub with no signature is one that takes any number of
arguments and checks nothing; what it is handed is in `@_`, which
stays out of the language. With `@_`, `$_[N]` and a bare `shift` or
`pop` refused, as they are, such a sub cannot see its arguments at
all, and nothing it prints can differ from perl's.

**Q1. What a sub with no signature means.**

- **(a) Any number of arguments, each worked out, none seen. As
  perl.** *Recommended.* It is the first of "agree, fault, refuse",
  and it is what the commonest use wants: a callback that ignores
  what it is handed, `$stream->for_each(sub { $count++ })`, which
  with `sub () { ... }` dies under perl itself. `()` stays the way to
  say "takes none", with its fault.
- (b) The same as `()`: any argument is the fault for a wrong number
  of arguments. One meaning for both spellings, and a fault where
  perl runs on, at exactly the callback above.
- (c) Refused where the compiler can see a call that passes
  arguments to one (named subs, under D20's closed world), and (a)
  where it can't (methods, code references). Catches a slip, and is
  two rules.

**Q2. Which of them.**

- **(a) All three, by one rule decided now**: named subs at once
  (step 8 is built), anonymous subs when step 14 brings them,
  methods when step 17 does. *Recommended.*
- (b) Named subs and methods only, and anonymous subs asked again at
  step 14.

**Nothing to choose.** Inside a sub or a method with no signature,
`@_`, `$_[N]`, `"@_"`, and `shift` or `pop` with no array stay
refused, and the message says to give the sub a signature that names
what it wants. D80's fault for a slice past the end among a call's
arguments holds whatever the sub is. A wrong number of arguments is
never a fault for such a sub; everything else about it is D72's: its
value, its context, where it may stand, its name.

**What it moves.** D17's first point and D72's first sentence, each
amended by the new entry; `SURFACE.md`, "A sub without a signature"
(Cut to In, with `@_` and `shift` on it left Cut) and, under
Classes, "`method name { }` without a signature"; `LANGUAGE.md`,
Subs; `DIFFERENCES.md`, the row "`my ($x, $y) = @_;`", whose Curly
side becomes "name them in a signature" and stays an idiom, met
often. **The census**: 650 of the 2,633 probes refused by design are
refused first for a sub with no signature. 298 of them have nothing
else in sight that is cut, and go back to `run/`, most to be refused
there for a later step; the other 352 use `@_` or another cut, and
stay, under another row. SAME can only rise. *(As it went: all 650
went back and the census's own sorting returned 162 of them to
`by-design/`, the rest being refused first for something a later
step brings. The same run took in step 12b, built that hour, so the
two movements are one line of the file: 809 SAME before, 1,019
after, no WRONG, and one probe UNJUDGED for a hash's order.)* **Tests**: the refusal
test of a sub with no signature becomes a `same` test, and
`t/models/sub.py` gains calls of such subs with none, one and
several arguments, each with an effect, since the arguments run.

**Size.** Small: the parser takes a block where it wants a bracket,
and a sub so written skips the count of its arguments. No review of
its own; the nine programs above are its statements about perl, and
go into `claims.py` when it is decided.

**Overloading** was the other thing `grey-static` wanted, 18 of its
files, 13 of them for nothing else. *Stevan, 2026-11-26: revisit it
with the class system.* Step 17's proposal takes it up; it is Cut
in `SURFACE.md`, with no decision of its own.

### The port of grey-static, less its concurrency (planned)

**As compiled, 2026-11-29** (the counts below were made by pattern
before step 17, and are kept as they were written): `functional/`,
`stream/` less Throttle, Debounce and Timeout, `datatypes/util/` and
`datatypes/numeric/` are built, as step 24's second and third parts,
the last two after class methods came in (D323). Of what follows, the
numeric classes are done and D171 holds nothing back any more. What the rest meets, compiled
file by file: the five collections each have a class method (`of`,
`empty`, D171), `use overload '""'`, and `any`/`all` (Later); `Map`
prints `keys` in perl's order, which a test can't show; the four
numeric classes have 14 subs in a class between them (7 in `Tensor`),
four `my sub`s, a `package Tensor::Ops` of 28 subs, named `sub`, `eq`
and `and` among them, POSIX's `floor` and `ceil` (22d) and arithmetic
overloading. **D171 is what holds most of it**: 12 of the 48 files of
`functional/`, `stream/` and `datatypes/` have a class method (11 a sub
in a class, and `Stream::Collectors` subs in a package), which the
survey below predates. `io/stream/` and `time/stream/` were not
tried. Whether these classes become a library is step 18's question
(how a module is found; a library perl can load, or there is no
oracle), not this port's.

*Stevan, 2026-11-26: "lets plan to port everything except the
concurrency parts. We already have plans to add proper concurrency to
the runtime, so we can hold off on this until later, and use
grey-static for input during that step." And before it: the loader,
`error`, `source`, `mop`, `logging` and `tty` are not wanted. Counted
by pattern over the source, comments and POD taken out; an estimate,
and no file of it has been compiled.*

**What is to be ported**: 57 modules, about 2,300 lines of
`stevan/grey-static`'s `lib/grey/static/`: `functional/` (7),
`stream/` (30), `io/stream/` (5), `time/stream/` (4), `datatypes/`
(11). `concurrency/`, 41 modules, is **input to step 29** and is not
ported before it.

**As the language is agreed today**, D105 counted in: 39 modules
would run as written, 1 with small edits, 7 are held only by `use
overload`, and 10 by something cut. All 57 are `class`es, so none
runs before step 17.

**What remains, in the order it is needed.**

1. *Steps to build*, by how many of the 57 modules need each: 17,
   classes (57: `field`, `:param` 45, `:reader` 22, `:isa` 35,
   `ADJUST` 20, and `method` with no signature in 45); 16, `qw` (57,
   for `use experimental qw[ class ]` alone, which wants a line in
   D16's list of pragmas and nothing else of step 16; `sprintf` in
   5); 12, hashes (32); 13, references (23); 14, closures and code
   references (21); 18, `use` of the program's own modules (20); 15,
   `die` and `try` (4); 19, regexes (1 file); 21, files and
   directories (`io/stream`, 5); 22, the clock (`time/stream`, 4).
2. *To decide, each at its step.*
   - **Overloading** (17): 9 modules. Seven want only `""`, how an
     object prints; `Tensor` and `Scalar` want arithmetic and
     comparison. A proposal that took `""` alone would free seven.
   - **`@$x`, `%$x`, `$$x`** (13): 116 uses in 6 modules. The surface
     has them Later, with a note that step 13 proposes cutting them;
     this is the evidence against, or 116 edits to `->@*`.
   - **How a module is found** (18): grey-static is loaded by its
     loader, which sets the paths; the port needs plain `use
     Stream;` and a rule for where `Stream.pm` is.
   - **`ref($x) eq 'CODE'`** and `blessed`, `refaddr` (13, 17): 23
     and 32 uses. `ref`, `blessed` and `refaddr` are In; `use
     Scalar::Util qw[ blessed ]`, in 5 modules, is a line to delete
     or to accept as saying nothing, since `use v5.42` imports them.
   - **POD and `__END__`**: 8 modules, 566 lines of it. Cut today,
     "POD later" (16): a comment, when someone wants it. This port
     wants it.
3. *What the port has to change* (D8: examples bend).
   - **The `Error` class**: 68 `Error->throw(...)` in 18 modules, of
     the part that is not wanted. A small class of the port's own
     with `throw`, or a plain `die`.
   - `wantarray` in `Stream.pm`, once (`return wantarray ? @result :
     $result[0]`): two methods, or always the list.
   - `@_` in `List.pm`, twice; `->can(...)` in `FromIterator.pm`,
     twice, as a test of what an object is, where `isa` says it.
   - Implicit `$_` and `map EXPR,`: 11 uses in 6 modules. `... or
     return`, `... and last`: 3 uses in 2.
   - `Time::HiRes` in the four modules of `time/stream`, and
     `Path::Tiny` in two of `io/stream`: whatever steps 21 and 22
     give in their place.
4. *Its tests.* `t/grey/static/` is `Test::More` scripts, 112 of
   them; those for these modules wait for step 18's answer on
   `Test::More` (the plan has PerlOnJava's suite waiting on the same
   thing), or are ported as golden tests with perl's own output.

**The order this suggests**: `functional/` first, 7 modules that are
classes round a code reference and need nothing but steps 13, 14 and
17; then the 27 of `stream/` that run as written; then `datatypes/`,
on the overloading answer; `io/stream/` and `time/stream/` last, on
steps 21 and 22.

## Example-port table

| Example | From | Needs | Status |
|---|---|---|---|
| 44 programs of the examples' own, and `examples/BENDS.md` | written for step 24 | steps 8 to 16 | built (2026-11-27): each `examples/NAME.pl`, a `same` test held to perl |
| Factorial, Fibonacci, gcd, even and odd | Opal `tests/` | step 8 | built: `examples/factorial.pl`, `fibonacci.pl`, `gcd.pl`, `even-odd.pl`; gcd's `($a, $b)` bent (D55) |
| 99 bottles | Opal `tests/` | steps 6, 16 | built: `examples/bottles.pl`, as Opal wrote it and as a Perl programmer would |
| Ackermann, Hanoi, Collatz, binomial | Opal `author/TESTING.md` | step 8 | built: `examples/ackermann.pl`, `hanoi.pl`, `collatz.pl`, `binomial.pl`; the deep ones carry `no warnings 'recursion';` (D67), all under D68's limit |
| Sum of digits | Opal `author/TESTING.md` | steps 8, 22 (`int`) | built, bent: `examples/sum-digits.pl` takes the digit off before dividing, for want of `int` |
| Opal's `t/*.t` with a TAP library in the language | Opal `t/`, `lib/Test.opal.pm` | steps 14, 18 | waits; the library leans on dynamic scope and must change (D8) |
| `Chalk::Grammar::Symbol`, `Rule` | Chalk `lib/Chalk/Grammar/` | step 17 | waits |
| About 25 small programs: subs, classes, references, `try` | Crayon `docs/superpowers/plans/2026-03-31-crayon-interpreter.md` | steps 8 to 17 | waits; their expected values were written by hand and some are wrong, so perl writes them (D7); four must bend (`show 42`, `:writer`, roles, a subclass reading a parent's field). Not on the machine of 2026-11-27, and not ported; 44 programs of the examples' own cover their subs, references and `try` |
| The graded corpus, tier by tier | perl5-son `t/corpus/mdtest/pvm/` | step 11 | waits on D11 |
| Streams, the functional classes, datatypes, concurrency: 98 modules, about 4,000 lines | `stevan/grey-static`, `lib/grey/static/` (`stream/`, `time/stream/`, `io/stream/`, `functional/`, `datatypes/`, `concurrency/`) | steps 12 to 17, 18, 22 | `functional/`, `stream/` (27 of 30), `datatypes/util/`, `datatypes/numeric/`, `concurrency/util/` and `concurrency/reactive/` built (2026-11-29 and 30): `examples/grey-functional.pl`, `grey-stream.pl`, `grey-util.pl`, `grey-tensor.pl`, `grey-vector.pl`, `grey-matrix.pl`, `grey-executor.pl`, `grey-flow.pl`, `grey-flow-more.pl`, as step 24 has them; the actors wait for step 29, and the rest as as the plan of it under Proposals says. Surveyed by pattern, 2026-11-26, a sub with no signature allowed (D105): 59 modules as written, 4 with small edits, 13 held only by `use overload`, 22 by something cut (`@_` in 7, `Time::HiRes` in 5, `Scalar::Util` in 5, which `use v5.42` imports already). The loader, `error`, `source`, `mop`, `logging` and `tty` are not wanted (Stevan) |
