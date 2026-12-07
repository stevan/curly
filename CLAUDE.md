# Curly

Curly is a cleaned-up Perl 5 with a runtime of its own. A program it accepts is
Perl 5.42 once its annotations are erased, and prints what perl prints
unless it stops loudly first; what Perl has that the language cuts is a
compile error or a fault, never a different meaning. The compiler is
TypeScript run by Node as it is, and emits C that links with a C
runtime. The driver is `curlyc`, and a program is a `.pl` file.

## Status

The state of the build, short. The per-step log, with every account,
count and census total as written at the time, is
[`docs/STATUS-LOG.md`](docs/STATUS-LOG.md); it is not loaded by default
and its numbers are stale on arrival. Current numbers live in
`t/census/census.json` and in the output of `make test`.

**Built**: steps 0 to 7, 8, and 9 to 16 (16d and what the census's reading asked for
with it), 17a (classes, and class methods, D323), 17b (roles, refereed
by the roles perl, mended, D332 to D337), 17c (representations,
refereed by a translation to blessed packages, D338 to D341), 18a (modules: the program's own files, `use`, packages, D344 to D346), 18d (imports: `:export` and a list on the `use`, refereed by `t/oracle/importer.pm`, D350), 19 (regex matching), 20a (`tr` and `y`, D351 to D362), 20b (`split`, D363), 20c (`s///`, D364), 21a (stdin, `@ARGV`,
`%ENV`, `exit`), 21b (files and handles) and 21c (file tests,
`unlink`, `rename`, `mkdir`, `rmdir` and directories, D399 to D406)
and 21d (a file whose handle for writing was dropped without `close`
is not opened again or measured, D413),
22a to 22c (numbers and the virtual clock) and 22d (`gmtime`,
`localtime`, `sleep`, `floor` and `ceil`, with `times` and `use
integer` cut, D407 to D412), and 25a (gradual types on scalars, parameters,
returns and fields, checked and erased, refereed by perl through
`curlyc --erase`, D365 to D373), and 25b (what is in a container:
25b-i, `my Int @a`, `my Str %h`, a stamp on each array and hash,
held at every store, D374 to D381; 25b-ii, `ArrayRef[T]` and
`HashRef[T]`, a reference to a container of that stamp exactly, and
`[ ... ]` at a typed place made with it, D377, D382), and 25c (a
method call through a typed receiver has its method's type, each class
held to the declarations above it, arguments and `new`'s pairs held
where written, a requirement's `returns`, D383 to D390), and 25d (a
test narrows a typed variable's type in a block, an arm or the rest of
a block after a guard, up to the first write of it; the typed loop
over input, D391 to D398); the examples of step 24 that do not wait, and
ports of grey-static (`functional/`, `stream/`, `datatypes/util/`,
`datatypes/numeric/`, `concurrency/util/` and `reactive/`; the actors
wait for step 29); the
fuzzer and several independent reviews; the benchmarks against perl
(D325, `make bench`), with six of grey-static's ports (Stream, Flow
and its scaling, two networks; `make grey-bench`); D330, a dereference
without braces and `$_` where perl reads it unwritten. **Not built**:
the core modules (`List::Util` and the rest, D347), 8b (the limit on
recursion measured as well as counted, D68's mend), 18b (foreign functions, D329,
after 18) and 18c (Curly modules used from Perl, D343), 20d (`qr`, `\Q$x\E` and named captures, D351),
22e (the
numeric operators' Int branch in place), 23 (the
prelude), a sub's own type (D389), and
26 onward (types put to work, the metaobject protocol, concurrency,
tooling).

**Next**: not chosen. The regexes are built but for `qr`, which is outlined; foreign functions were recommended to follow them. (Two proposals are waiting for Stevan, each reviewed and amended: step 22e, the numeric operators' Int branch in place, and step 26's first part, the proven tests not made. 22e's review found D68's count of the C stack unsound under clang today, T1002: that mend, step 8b, is proposed too, and 22e recommends it first.)

Not agreed: what the decisions leave to steps, listed at the end of
[`docs/DESIGN.md`](docs/DESIGN.md).

## Where to look

Do not read the documents through; they total over a megabyte. Grep
first, and read the part that answers the question. `docs/INDEX.md`
(`make index`) lists every decision, plan step and trap with its line
number.

| Question | Read | It answers |
|---|---|---|
| What does the language do, for someone writing programs in it | `docs/LANGUAGE.md` | the language as it is |
| What was agreed about the design | `docs/DESIGN.md` | the language and implementation as agreed; **(open)** marks an unconfirmed proposal |
| Is a Perl construct in, a fault, later, or cut | `docs/SURFACE.md` | one row per construct |
| How it differs from Perl, for a Perl programmer | `docs/DIFFERENCES.md` | losses by feel, how often met, where (D103); decides nothing; `make test` holds it |
| Why is something refused or faulted, and what was turned down | `docs/DECISIONS.md` | grep by D-number; check it before "improving" something |
| What a step built, and what is still to come | `docs/PLAN.md` | open steps in full, built ones as stubs |
| The account of a built step | `docs/PLAN-ARCHIVE.md` | proposals, reviews and "as built" accounts |
| Where the obvious implementation is WRONG | `docs/TRAPS.md` | the programs, by step, with perl's output |
| What happened in each step, with its counts | `docs/STATUS-LOG.md` | the old per-step log |
| Every decision, step and trap, one line each | `docs/INDEX.md` | line numbers into the files above |
| The five projects this learned from | `docs/BACKGROUND.md` | optional |

The process is the workbench's: `docs/PROCESS.md` and `docs/MODELS.md`
in `pmmc-labs/esoteric-language-workbench`.

## Working rules

- **At the start of every session, bring the checkout up to date with
  main** (`git fetch origin main` and merge it) before any other work.
  Work on an old main collides with what landed since: decision and
  trap numbers taken twice (D325 to D327 were first D323 to D325), and
  runtime changes made against code that has moved.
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
- Update the Status section above as steps land (the short state and
  the Next pointer; the step's own account goes in `docs/STATUS-LOG.md`
  and `docs/PLAN.md`). A step's state is changed first in `docs/PLAN.md`'s
  "Where the steps stand", the one table of it (D331); `t/checks.py
  steps` holds the Status's **Built**, **Not built** and **Next** to it,
  and `make decisions` draws it. It is the only handoff: there is no `docs/plans/`, and a plan that isn't a step in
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
- **The referee of representations** (D338): `tools/repr-referee/`,
  a translation to blessed packages that perl 5.42 runs, for a program
  with `:repr` in it; `t/checks.py` sends such a test through it, under
  the roles perl when it also declares a role, and `make checks` holds
  it to its own tests (`check.sh`).
- **The roles perl** (D181, D186), for a program with a role in it
  and nothing else: `tools/perl-roles/build.sh [PREFIX]` (default
  `/opt/perl-5.42-roles`), about three minutes, or perlbrew with the
  plugin (`tools/perl-roles/README.md`). A build is stamped with its
  patch's checksum: `build.sh --if-stale` builds only when the perl
  there is not the patch's as it is now, `--check` says so and builds
  nothing, and `make doctor` fails on a stale one. The environment's
  setup script calls `--if-stale` after 5.42 (D334), so that a machine
  kept between sessions cannot referee with an old patch's perl, and
  names it `CURLY_PERL_ROLES`;
  `claims.py`'s `roles` rows run under it, and so does every golden
  test that declares a role (`t/checks.py`'s oracle, D334).
- Python 3 for `t/checks.py` and the models.
- `make doctor` checks the setup, and `t/run.sh t/000-say.pl` should
  end `1 tests, 0 failed`.

## Layout

| Path | |
|---|---|
| `bin/curlyc.ts` | The driver: `curlyc [-I dir]... -o out file.pl` |
| `compiler/src/` | One file per pass, and `format.ts`, a format's conversions (step 16b), and `regex.ts`, a pattern's parser and its program for the matcher (step 19) ... (full text in `docs/LAYOUT.md`) |
| `compiler/tests/` | Unit tests, per pass |
| `runtime/` | `rt.h`, `rt.c` ... (full text in `docs/LAYOUT.md`) |
| `t/` | Golden tests `NNN-name.pl` and `.expected` ... (full text in `docs/LAYOUT.md`) |
| `docs/` | The documents above ... (full text in `docs/LAYOUT.md`) |
| `bench/`, `tools/bench.py`, `tools/bench-run.c` | The benchmarks (D325): each `NAME.pl` takes its size from `@ARGV` and names its kind and sizes in its first lines; `bench.py` holds every run to perl and times it; `bench-run.c` is its launcher, which measures memory |
| `bench/grey/`, `tools/grey-bench.py` | The ports' benchmarks' scenarios, and the script that makes each `bench/grey-NAME.pl` from its scenario and an example's classes (`make grey-bench`; `make test` checks they are current) |
| `examples/` | Step 24's programs, each `NAME.pl` and `NAME.expected`, a `same` test held to perl; `BENDS.md`, every refusal or fault the programs met and what was written instead, by decision, and the five refusals it would loosen |
| `compiler/src/regex.ts` | Step 19's pattern compiler: a pattern to the matcher's instructions and classes (D225 to D244) |
| `compiler/src/trans.ts`, `runtime/trans.c`, `t/models/trans.py`, `docs/briefs/step20a-tests.py`, `step20a-refusals.py`, `step20a-mutations.py`, `step20-review/` | Step 20a: a `tr`'s lists made a table of ranges (D358), the runtime's count and new string, the model (t/8890 to t/8893), the tables of its golden tests, its breakages, and the review of step 20's proposal |
| `runtime/subst.c`, `t/models/subst.py`, `docs/briefs/step20c-tests.py`, `step20c-refusals.py`, `step20c-mutations.py` | Step 20c: `s///`'s matches found at once and its new string made, for the loop the generated code drives (D352 to D355, D364), the model over `rematch.py` (t/9110 to t/9112), the tables of its golden tests, its breakages |
| `runtime/split.c`, `t/models/split.py`, `docs/briefs/step20b-tests.py`, `step20b-refusals.py`, `step20b-mutations.py` | Step 20b: `split`'s walk on step 19's matcher (D356, D357, D359), the model over `rematch.py` (t/8990 to t/8992), the tables of its golden tests, its breakages |
| `compiler/src/types.ts`, `compiler/src/erase.ts`, `runtime/type.c`, `t/harness/annotated.ts`, `docs/briefs/step25a-tests.py`, `step25a-mutations.py`, `step25-review/` | Step 25a: the type pass, which refuses and says what the C tests (D368), after the checker; the erasure (`curlyc --erase`, D365); the runtime's two tests; the oracle's reading of every file by the parser (`t/checks.py erasure`, D371); the three tables its golden tests are written from, t/9200 on; its breakages, and the oracle's own checks broken (`--oracle`); the two readers' review of its proposal |
| `docs/briefs/step25b-tests.py`, `step25b-mutations.py`, `step25b/` | Step 25b-i: what is in a named container (D374 to D381). The stamp is `runtime/rt.h`'s `holds`, `holds_how` and `holds_of`, and `rt.c`'s `held` and `kept`; the type pass's part is in `types.ts`. The three tables its golden tests are written from, t/9400 on; its breakages; `step25b/measure.py`, what a stamp costs a program with no annotation; `step25b/review/`, the review of the proposal, and `step25b/build-review/`, of the build |
| `docs/briefs/step25b-ii-tests.py`, `step25b-ii-mutations.py`, `step25b-ii/` | Step 25b-ii: `ArrayRef[T]` and `HashRef[T]` (D377, D382). Nothing of the runtime's but `type.c`'s test of a reference's container's stamp; the type pass's part is `refof` and `expect` in `types.ts`. The three tables its golden tests are written from, t/9500 on; its breakages; `step25b-ii/build-review/`, the review of the build |
| `docs/briefs/step25c-tests.py`, `step25c-mutations.py`, `step25c-review/`, `step25c/` | Step 25c: method calls, overrides, a requirement's return (D383 to D390). All of it in `types.ts` (`sigOf`, `keeps`, `held`, `called`) but `returns` on a requirement, the parser's and `compose.ts`'s. The tables its golden tests are written from, t/9600 on, D385's own among them (t/9710 on); its breakages; `step25c-review/`, the review of the proposal, and `step25c/build-review/`, of the build |
| `docs/briefs/step25d-tests.py`, `step25d-mutations.py`, `step25d-review/`, `step25d/` | Step 25d: narrowing (D391 to D398). All of it in `types.ts` (`factsOf`, `walkBody`, `region`, `writesIn`, `foreign`) but the typed loop over input's one test in the generator. The tables its golden tests are written from, t/9800 on, D397's own among them (t/9900 on); its breakages; `step25d-review/`, the review of the proposal, and `step25d/build-review/`, of the build |
| `docs/briefs/step8b/` | Step 8b's proposal's evidence: `frames.py`, each generated function's C frame against D68's count, under gcc and clang, over every program that compiles; `prototype.patch`, the stack measured beside the count; `stack.sh`, T1002's programs with the runtime as it is and with the patch |
| `docs/briefs/step22e/` | Step 22e's proposal's evidence: `rtfast.h`, the operators' Int branch in place; `equiv.c`, each held to the runtime's operator over every pair of 29 edge values, and made to fail; `measure.py`, every benchmark with and without it, and against `rt26.h`, the helpers on a type's proof that step 26's first text proposed |
| `docs/briefs/step26/` | Step 26's proposal's evidence: `ports.py`, the `grey-*` benchmarks made again with the type review's annotated classes, timed untyped, typed and with the proven tests behind the knob, and (`--count`) what a typed program's tests and operations are; `step25-cost.py`, the benchmarks before step 25 and after; `arith.pl` and `calls.pl`, two benchmarks typed |
| `exp/`, `tools/decisions/` | The workbench's: its experiments (`MODELS.md` cites them) and the decision-log browser |
| `docs/briefs/fuzz/` | The differential fuzzer: `modgen.py` and `modrun.py`, programs of several files (step 18a), `gen.py`, `run.py`, `front.ts`, `reduce.py`, `breakages.py`, `refusals.py` (D246's and D247's refusal tests), and `README.md`, how to run it, what it found and its totals |
| `tools/repr-referee/` | The referee of representations (D338): `translate.pl` writes a program's `:repr` classes as blessed packages for perl to run; `check.sh` its own tests |
| `tools/perl-roles/` | The roles perl (D181, D186): `roles-5.42.0.patch`, `build.sh`, a `Devel::PatchPerl` plugin, and `README.md`, what the patch is made of and how it was checked |
| `docs/briefs/census-open/` | The census's open refusals read (2026-11-27) ... (full text in `docs/LAYOUT.md`) |
| `t/census/import_more.py` | More probes for the census ... (full text in `docs/LAYOUT.md`) |
| `runtime/more16d.c`, `runtime/cases16d.c` | Step 16d's runtime, which rt.c includes ... (full text in `docs/LAYOUT.md`) |
| `docs/briefs/claims16d.py`, `step16d-tests.py`, `step16d-cases.py`, `step16d-mutations.py`, `step16d-review/` | Step 16d's and the census's part's ... (full text in `docs/LAYOUT.md`) |
| `runtime/dir.c`, `runtime/date.c`, `docs/briefs/step21c-tests.py`, `step22d-tests.py`, `step21c-22d-mutations.py`, `step21c-22d-review/` | Steps 21c and 22d (D399 to D412): the file tests, `unlink`, `rename`, `mkdir`, `rmdir` and a handle's directory, which rt.c includes after `file.c`; dates, `sleep`, `floor` and `ceil`, after that. The tables their golden tests are written from, t/7100 to t/7224 and t/7250 to t/7294; their breakages; the review of the two proposals, with its probes |
| `docs/briefs/step21d-tests.py`, `step21d-mutations.py`, `step21d/` | Step 21d (D413): the files of dropped handles are `runtime/file.c`'s `dropped` list, asked by `file_open` and by `dir.c`'s `file_ask`. The table its golden tests are written from, t/7300 on; its breakages; `step21d/`, the first proposal's probes, generator and prototype (the exact mend, withdrawn), the loud one's, and `review/`, the review that ended the first |
| `runtime/io.c` | Step 21a: stdin, `@ARGV`, `%ENV`, `exit` and `printf STDERR`, which rt.c includes after `format.c` |
| `t/models/io.py` | Step 21a's model: lines in every context, bytes and UTF-8, `eof`, `@ARGV`, `%ENV`, `exit`, the handles, and each fault's edge |
| `docs/briefs/claims21.py`, `step21-refusals.py`, `step21-mutations.py`, `step21-review/` | Step 21a's claims (a row may give perl stdin, `args` and `env`), its refusals' table, its breakages, and the two reviews ... (full text in `docs/LAYOUT.md`) |
| `runtime/file.c` | Step 21b: files and handles (`open`, `close`, a line and `eof` of a handle, `print` to one, `$!`, perl's errno, the files a collection closes), which rt.c includes after `io.c`; `runtime/tests/file.c` is its own test |
| `t/models/file.py` | Step 21b's model: a file is bytes and a handle a record; reading in every context, writing, handles as values, `open or die`, what a `die` exits with, the handle a message names, and each fault's edge |
| `docs/briefs/step21b-refusals.py`, `step21b-mutations.py`, `step21b-review/` | Step 21b's refusals' table, its breakages, and its review ... (full text in `docs/LAYOUT.md`) |
| `docs/briefs/step17a-review/` | The independent review of step 17a ... (full text in `docs/LAYOUT.md`) |
| `compiler/src/compose.ts`, `docs/briefs/step17b-refusals.py`, `step17b-review/` | Step 17b: roles composed into the classes that do them before the resolver reads anything (D332), its refusals' table, and its reviews ... (full text in `docs/LAYOUT.md`) |
| `compiler/src/load.ts`, `docs/briefs/step18-tests.py`, `step18-mutations.py`, `claims18.py`, `step18a-review/` | Step 18a: the loader, which finds and reads a program's own modules and makes one program of them (D344); the table its golden tests are written from, each with a directory of modules, `t/NNNN-mod-NAME.lib`; its breakages; its claims about perl; the review of its proposal |
| `t/oracle/importer.pm`, `docs/briefs/step18d-tests.py`, `step18d-mutations.py`, `step18d-review/` | Step 18d: the referee of imports (D350), which gives perl `:export` and a lexical import and which the oracle loads for a test that exports; the table its golden tests are written from; its breakages; the review of its proposal |
| `docs/guts/`, `tools/guts/` | The runtime illustrated (`make guts`): `page.html`, the page; `build.py`, `layout.c`, `examples/` and `listings/`, what it is checked against ... (full text in `docs/LAYOUT.md`) |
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
- `make guts`: `build/guts.html`, the runtime's memory and execution
  drawn, from `docs/guts/page.html`. The build reads every size and
  offset from the runtime as compiled, runs every program the page shows
  and holds it to perl, and finds every line of C it quotes in that C;
  it fails, writing nothing, when one of those is no longer true. The
  steppers' states are written by hand. About three seconds; not part
  of `make test`.
- `node bin/curlyc.ts [-I dir]... -o out file.pl`: compile and link;
  `-I` names a directory of the program's own modules, as perl's does
  (D344), with no leading `./` and no trailing slash. It writes
  `out.c` and `out.rt.o` (the runtime, compiled) next to `out`. Exit codes: 0 ok; 1 a refusal, `FILE:LINE:COL:
  message` on stderr and no binary; 2 usage, the toolchain, or a file
  it can't read or write; a fault in the compiler itself is `curlyc:
  internal error: ...` with Node's stack, and 2.
- `node bin/curlyc.ts --erase [--module Name] file`: the file with its
  type annotations made blanks, on stdout, which is Perl (step 25a,
  D365); every line and column is where it was. `python3 t/checks.py
  erasure`: every Perl file of the tree read by the parser and by the
  check's own regular expression, which must agree on which carry an
  annotation (D371); part of `make checks`, a few seconds.
- `python3 t/checks.py differences`: `docs/DIFFERENCES.md` alone, its
  programs run under perl and the compiler; part of `make checks`.
- `make exe SRC=examples/gcd.pl [NAME=g]`: a program built to
  `build/exe/NAME` and linked as `./NAME` in the working directory, one
  for each file of `SRC`, all on one compiled runtime, rebuilt when the
  source, the compiler or the runtime is newer; `make exe-clean` removes
  them and the links (`tools/exe.sh`).
- `make bench`: each program of `bench/` held to perl and timed, at
  three sizes: CPU time, the ratio, memory, the compile time, and how
  time grows with the size against perl (D325). About three minutes,
  real time, and not part of `make test`; a run that differs from perl
  fails it, and a cost that grows faster than perl's is a warning.
  `BENCH="calls hash"` runs some, `BENCH_ARGS=--quick` each once at its
  smallest size; `python3 tools/bench.py --help` for the rest.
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
  since step 22 `CURLY_TIME`, the virtual clock (D206), which it sets too,
  with `TZ=UTC` for `localtime` (step 22d, D408);
  and `CURLY_RE_PLAIN` (D240), the matcher with nothing remembered, which
  no test's knobs set and the matcher's own tests do; and
  `CURLY_TYPE_CHECK_ALL` (step 25a, D368), every typed place tested as
  the program runs, the ones the checker proved too, whose failing is
  `internal:` and the compiler's bug: `t/knobs.sh` sets it for every
  test.
  `CURLY_RT_OBJ`, a path: the driver links the runtime compiled there,
  compiling it there first if it is not, instead of compiling it next to
  each program (the test scripts set it for a run, and remove it).

A compiled program prints to stdout and exits 0. A fault is `fault:
MESSAGE at FILE line N.` on stderr and exit 1, after whatever stdout
had. An uncaught `die` is its message on stderr and exit 255. The
golden tests check stdout and stderr together, plus `exit: N` when the
status isn't 0.
