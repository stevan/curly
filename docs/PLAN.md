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
| 18a | Modules: files, `use`, packages (D344) | proposed |
| 18d | Modules: imports, and the core modules | outlined |
| 18b | Foreign functions (D329) | outlined |
| 18c | Curly modules used from Perl (D343) | outlined |
| 19 | Regexes: matching | built |
| 20 | Regexes: `s///`, `split`, `tr`, `qr` | outlined |
| 21a | stdin, `@ARGV`, `%ENV`, `exit` | built |
| 21b | Files and handles | built |
| 21c | File tests, `unlink`, `rename`, directories | outlined |
| 22a | Numeric functions | built |
| 22b | Bit operators | built |
| 22c | `rand`, `srand`, `time` and the virtual clock | built |
| 22d | `localtime`, `gmtime`, `sleep`, `times`, `use integer` | outlined |
| 23 | The prelude, in the language | outlined |
| 24 | Examples: those that don't wait built, the actors wait for 29 | begun |
| 25 | Gradual types: annotations, checked and erased | outlined |
| 26 | Gradual types: put to work | outlined |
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

##### Left to 18d, outlined and not proposed

Imports: `builtin::export_lexically` in one spelling of `sub import`,
which is what grey-static writes; it is lexical, so it needs no package
variable and is seen inside a class (T848), and it warns `experimental`
at each call, so D16 would take `no warnings 'experimental::builtin'`.
`Exporter` and `our @EXPORT_OK` stay cut (D19). The core modules
(`List::Util`, `Scalar::Util`, `POSIX`, `constant`) wait for imports and
for step 23.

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

**Step 19 is built** (matching, with the step limit, D225 to D244). Its proposal, review and "as built" accounts are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md). **Step 20 (substitution, `split`, `tr`, `qr`, named captures) is not built and not proposed**; the paragraph above is its outline.

### 21. Files and the outside

Built: 21a (stdin, `@ARGV`, `%ENV`, `exit`) and 21b (files and handles). The proposal, reviews and "as built" accounts are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md). **21c is not built.** Its outline and what it must see, copied verbatim from the archived text:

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

**Left for 21c**: file tests (`-e -f -d -s`), `unlink`, `rename`,
`mkdir`, `rmdir`, `opendir` and its kin. It must see D276 (a file test
or an `unlink` of a file open for writing sees what perl has written
and the runtime has not), D272 (each sets errno when it fails), and
D282 (a directory per run is there already).

### 22. Numbers and time

Built: 22a to 22c (numeric functions, bit operators, `rand`/`srand`, the virtual clock). The proposal, review and "as built" account are in [`PLAN-ARCHIVE.md`](PLAN-ARCHIVE.md). **22d is not built**; copied verbatim from the archived text:

22d, left (D200): `localtime` and `gmtime` (perl's lists and its
string of the date, and for `localtime` the machine's time zone, which
the oracle and the program would have to agree on), `sleep` (which
would move the virtual clock), `times`, `use integer` (signed bit
operators, another meaning for every arithmetic operator), `ceil` and
`floor` from `builtin` (they wait with `trim` and `indexed`).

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

To be proposed. Annotations on variables, parameters, fields and
returns, checked over the tree and erased (`curlyc --erase` prints the
Perl); then types put to work, removing the runtime's checks where a
value's type is known, and turning D18's fault and several of D15's
into refusals. Starting points: Chalk's lattice and `Maybe[T]`
(`BACKGROUND.md`), Opal's typed builtins, Allium's tower. D2 holds:
erased, it's Perl.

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
