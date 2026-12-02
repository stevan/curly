# The differential fuzzer

Each step of the language was held to perl by its own model and its own
review, feature by feature (`t/models/`, `docs/briefs/step*-review/`).
This is the first check across the features: whole programs, generated,
compiled, run, and held to perl 5.42.

**Since 2026-11-28 (branch `fuzz2`) it has three generators and a
judge that runs more**: "The second run", below, says what changed, what
the breakages showed, what it found and its totals; the sections after
it are the first run's account, kept as written.

## Modules (step 18a, 2026-12-02)

**A generator and a runner of their own**, `modgen.py` and `modrun.py`,
for programs of several files (D344 to D346): the typed generator writes
one file, and what 18a changed is what files do to each other.

    python3 docs/briefs/fuzz/modrun.py FIRST COUNT [--jobs N] [--out DIR]
    python3 docs/briefs/fuzz/modgen.py SEED [DIR]      # one program, to read

`modgen.py` writes a main file and a graph of one to eight modules with no
cycle (and, since step 18d, their imports: "Imports", below), each a package of subs, a file of classes, or a role (a third of
the programs have one, and go to the roles perl), with `package NAME { }`
blocks, variables of its own that its subs, methods, `ADJUST` blocks and
closures change, and statements that run as it loads: prints, objects
made and called, loops, a `try`, a `warn`, a `\&` taken and called,
`__FILE__`, `__LINE__` and `__PACKAGE__`. A sub calls what was written
before it or what its file uses, by a bare name in its own package and a
whole name elsewhere; every value is a small whole number or a string.
The package line stands before or after the `use` lines, as perl takes
either.

**Two programs in three are mutated**, one or two ways of eighteen, into
what the rules are about: a `use` dropped, moved below a statement, given
a list, closed into a cycle, or the lines shuffled; a package line
renamed, dropped or said twice; a package block added under a name that
is there already; a module shadowed in a second `-I` directory, before or
after the first; a sub named as a class; a module naming a sub of the
main file; a whole name made bare; a name of a file the main file does
not use; `use open` in one file; a `die`, an `exit` or a `warn` as a
module ends; a `1;`, a `0;`, an `__END__` or a `return` there. A mutated
program may be refused, may die under perl, or may run, and the judge
asks only that one that compiles and runs without a fault prints what
perl prints: `run.py`'s judge, on stdout, stderr and the status, under
the knobs, perl under two hash seeds. A refusal of a program nothing was
done to is the generator's mistake or the compiler's, and one of each
kind is kept.

**What it found** (T879, T880; D348), both in its first two hundred
programs, both WRONG, both in programs nothing had been done to:

- `__PACKAGE__` in a module with no package line: perl's is the package
  of the `use` that first loads the file, `App` under `package App; use
  Bare;`, and the language said `main`. Found because the generator puts
  the package line on either side of the `use` lines.
- A role of another file, with a field, that reads a variable of its
  file, done by a class after a parent's fields or another role's: the
  roles perl warns `Variable "$count" is not available` and reads undef,
  where one file reads the variable and the language did. Refused, by
  Stevan's decision: a bad use of a role (D348). Reduced by a greedy
  deletion of lines over every file, and then by hand to its trigger.

**The run after both were mended**: seeds 0 to 19,999, 37 minutes on four
cores.

| | Not mutated | Mutated |
|---|---|---|
| SAME | 8,573 | 4,194 |
| REFUSED | 402 | 6,811 |
| LOUD (a fault where perl dies or goes on) | 0 | 19 |
| UNJUDGED | 0 | 1 |
| WRONG, WARNS, CRASH | 0 | 0 |

The 402 refusals of programs nothing was done to are two kinds: 368 are
T880's own shape, which the generator still writes, and 34 are D76's
order of a concatenation, a rule of one file. The 19 faults are a
bare name that reached another sub of its name with other parameters
(`too few arguments`), where perl dies of the same. The unjudged program
is a mutation that made a sub call itself without end, and perl ran out
of memory. Every mutation ran several hundred times, and each but
`use-list` both ways: refused, and taken and the same as perl.

**Not covered**: `:repr` classes in modules; stdin; files; a module's
`die` under several `use` lines deep (the golden tests have it); more
than eight modules; names that differ only in case.

### Imports (step 18d, 2026-12-02)

`modgen.py` writes imports too (D350). A module marks about six in ten
of its own package's subs `:export`; a file takes about six in ten of
what each file it uses exports, a name once, and says so on the `use` as
`qw(...)`, as strings, or as strings in brackets; no sub of the file
then has an import's name. An import is called by its bare name three
times in four, at the top level, in a sub, in a class's method and field
default, in a role's method and in a `package NAME { }` block, and a
`\&` is taken of it. `modrun.py` gives perl the referee, `-It/oracle
-Mimporter`, for a program with `:export` in it.

Nine mutations more, the first five twice as likely: an export no longer
marked; a name added to a list, marked, not marked or not there; a name
taken out of one; a sub of the file, or of a block in it, with an
import's name (T881); a method with one; `:export(` hard against the
signature (T882); `:export` on a sub that had none, wherever it stands;
a name listed again, from its module or another; and a list that is not
names (`@ARGV`, `:all`, `'1.0'`, a version and a list, a name with a
newline, another package's name, `'calc' x 2`, an empty one).

**The run**: seeds 1000 to 20,999, 47 minutes on four cores.

| | Not mutated | Mutated |
|---|---|---|
| SAME | 10,554 | 3,108 |
| REFUSED | 568 | 5,751 |
| LOUD (a fault where perl dies or goes on) | 0 | 19 |
| WRONG, WARNS, CRASH, UNJUDGED | 0 | 0 |

It found nothing. The 568 refusals of programs nothing was done to are
the two kinds of the run before: 535 of T880's shape and 33 of D76's
order of a concatenation. The 19 faults are a call that reached a sub
with other parameters, as before, now also by a name taken out of a
list. Of the new mutations, the three that only break a rule were
refused every time (a sub with an import's name 196 times and once a
fault of the kind above, a method with one 102, `:export(` 184); the
other six went both ways, refused, and taken and the same as perl, each
at least 37 times.

**Not covered**: an import whose name is a class's (T890); `sub _`
(T888); a module called `B` (T889), which a golden test has; `: export`
and a second attribute, which perl takes and the language refuses.

## Roles (step 17b, 2026-12-01)

**The typed generator writes roles** (D332 to D337): in half the programs
that have classes, one to four roles before them, each with fields of its
own (`:param`, `:reader`, defaults that read file variables and call subs),
methods that change those fields, sometimes an `ADJUST`, sometimes a
required method its code calls, and `:does` of roles above it, so that a
role reached by two paths comes up. Each class may do one or two roles,
never one its parent does already (T802, T825); their methods, readers and
parameters are the class's in the generator's model, so the rest of the
program calls them, and a class writes a method for each requirement. A
role that requires a method and that no class does gets a class of its
own, `UsesN`, since the language reads a role's code where it stands. Every
role's name, field, parameter and method is unique in the program, so the
generator writes no composition that conflicts; no role has a `my method`
(T827). Each object is asked `does` of a role. **`run.py` asks the roles
perl** (`$CURLY_PERL_ROLES`, D334) of a program that declares a role, as
`t/checks.py` does.

**The run**: 400 typed programs from seed 1 (`FUZZ_MODE=typed`), 121 of
them with roles, 70 with `does`, 69 with a role that does a role: 398
SAME, 2 UNJUDGED (runaways, perl's too), no WRONG and no CRASH. **Broken on
purpose** (`breakages.py`, 12 and 13): the ADJUST blocks of a class's roles
run in post-order, seen after 7 programs; `does` true of every object, seen
after 3 (36 WRONG in the 400).

## The second run

### What changed

- **A typed generator, `typed.py`**, writes five seeds in eight (`gen.py`
  `generate` picks: `seed % 8 == 7` the context programs, `Ctx`; 0 and 4
  the first generator, `Gen`, now called the risky one; the rest typed;
  `FUZZ_MODE` overrides). It knows the kind of every variable and of
  every container's items (a small Int, a Num of halves and quarters, an
  ASCII string, a boolean, references to arrays and hashes of one kind,
  a scalar reference, a closure, an object of a known class, a file
  handle), so a value is never undef, a reference or a string where the
  language would fault: every element read has `//` after it, a store
  makes no hole (`$a[I % (scalar(@a) + 1)]`), `*` and `<<` are taken
  modulo, a divisor is never 0, a string in a loop or a sub is kept
  short, `rand` is always seeded. One program in eight of it is risky
  too: a statement in twenty may fault on purpose (an object or a
  reference where a string or a number is wanted, `~`, a negative
  shift, undef printed, a division by zero). What it writes, mixed with
  everything else and with names chosen again within a statement as the
  first generator does: **classes** (scalar, array, hash and object
  fields, `:param` with `=`, `//=` and `||=` defaults that read earlier
  fields and call subs, `:reader`, `:writer` chained and its value
  used, `ADJUST`, `:isa` chains two and three deep, `SUPER::`, `my
  method` and `->&`, methods that change fields and file variables,
  loops over fields in methods that call nothing, `die` in a method,
  objects in arrays, fields and closures, `isa`, `ref`, a method's
  argument that replaces the invocant, objects sorted by their methods
  and a `grep` over them, a class whose field is a file handle opened
  in `ADJUST`); **16d** (`scalar`, `$#a = N`, `undef @a`, `do {} while`
  and `until`, `EXPR or die`, `sort(...)`, the case escapes, `substr` of
  four, `quotemeta`, `scalar reverse`); **step 22** (`int`, `abs`,
  `sqrt` of squares, `hex`, `oct`, the bit operators and their
  assignments on numbers kept at or above 0, `rand` and `srand`);
  **step 19** (24 patterns, in a test, where one value and where a list
  is wanted, `/g`, captures that took no part); **step 21** (each
  program a small stdin, read by a line, all at once and in a `while`,
  `eof(STDIN)`; `@ARGV`, changed; `$ENV{...}`; `exit N` at the end;
  files written, appended, closed, read back by a line, all at once and
  with `eof`, a handle in an array and in a field, `print { EXPR }`,
  `$!` of a file that is not there).
- **The context programs** (`Ctx`) give back, besides what they gave,
  a match under `/g` and with groups, `<STDIN>`, `<$fh>`, and a
  method's value, in a class whose methods give back the same, called
  for nothing, for one value and for a list (T600, T601, T720, T721).
- **`run.py`** runs every program in directories of its own (`ours`,
  `plain`, `perl1`, `perl2` under the worker's), with its stdin, its
  arguments and its environment (`PATH=/usr/bin:/bin`, `FZ_A`, and the
  knobs, for perl too, D220); compares **the files a run leaves** when
  stdout, stderr and the status are the same (WRONG if they differ);
  runs the binary twice, **under the knobs of `t/knobs.sh` and with
  none but the clock**, and calls a difference between the two, an
  `internal:` message or a death by a signal **CRASH**, a finding of
  its own (a run out of memory under the cap is set aside); asks perl
  under the second hash seed only where the text has `%`, `keys`,
  `values` or `each`; writes a find's stdin, arguments and environment
  on its second line (`# io: ...`), which `reduce.py` reads; and counts,
  per program, the verdict of its first run and of its last
  (`first_run`, `final`, `by_mode` in `totals-*.json`).
- **The rate**: about 400 typed programs a minute on an idle machine,
  175 mixed; 140 to 230 a minute with two workers while another agent
  ran test suites (load 8 to 12 on four cores). The first run's best was
  37. Most of the gain is fewer repairs a program (3 runs where it was
  7) and the one perl seed.

### The fraction compared whole

The first fuzzer's own rule for a program that faults is to take the
faulting statement out and run it again, so what matters is how often a
run goes to its end. Measured on this tree, the first fuzzer alone
(seeds 3000000 to 3000399, the first generator and the context programs
as they were): **304 of 2,930 runs SAME, 10.4 per cent**, 2,607 LOUD;
and per program, 304 of 400 ended SAME after seven runs on average.
The typed generator alone (seeds 100 to 399): **299 of 404 runs SAME,
74 per cent**, 299 of 300 programs ending SAME, and the first run of
three in four SAME. Mixed as the fuzzer runs now, over the 30,000
programs of the long runs below: **27,948 of 94,742 runs SAME, 29.5 per
cent**
(the risky generator keeps the most runs, each a fault repaired), **93.2
per cent of programs compared whole at last** (27,948 of 30,000), and
**half of all programs SAME at their first run** (15,008) (the first fuzzer: about 2 in 10).
Of the typed programs, 99.5 per cent end SAME.

### Broken on purpose

`python3 docs/briefs/fuzz/breakages.py 900000 400` (and 600 for the
fourth, after the template it lacked): each breakage put in, the fuzzer
run from seed 900000 with `--stop`, the file put back.

| | Breakage | Seen after |
|---|---|---|
| 0 | Operand order (codegen.ts, `binary`) | 17 programs (WRONG) |
| 1 | A slice off by one (rt.c, `rt_list_add_slice`) | 2 (WRONG) |
| 2 | A late read made early (codegen.ts, `var`) | 5 (WRONG) |
| 3 | A method call's invocant read when it is worked out, not at the call (codegen.ts, `methcall`; T405, T429) | **not seen in 400**; a template was added (an argument that assigns the invocant, `typed.py`, `method_stmt`), then 35 (WRONG) |
| 4 | A class's fields made in the other order (codegen.ts, `genInit`) | 11 (CRASH: the program killed by a signal 11) |
| 5 | The `ADJUST` blocks of a chain run leaf first (codegen.ts, `genNew`, T400) | 70 (WRONG) |
| 6 | The watermark of a call one slot short, so a collection in a call empties the last variable in scope (codegen.ts, `arm`, T700) | 2 (CRASH: `not a value` under the knobs, the right answer without them) |
| 7 | A writer gives back the value it stored, not the object (parser.ts) | 11 (WRONG) |
| 8 | A match under `/g` where a list is wanted drops its last match (regex.c, `rt_match_list`) | 2 (WRONG) |
| 9 | `say` to a file handle writes no newline (file.c) | 4 (WRONG, by the file left and read back) |
| 10 | `$#a = N` shortens the array by one more (more16d.c) | 20 (WRONG) |
| 11 | Every line of a file but the last read where a list is wanted (file.c, `rt_list_add_lines_fh`) | 10 (WRONG) |

### What it found

| | What | Done |
|---|---|---|
| T780 | `[ ]` and `{ }` copy their items when the last is worked out, so a variable among them is read late, as in a list: `my $r = [($x //= 1), ($x = 5)];` holds `5 5` under perl, and `[$y, f()]` with `f` assigning `$y` holds what `f` left. D76's walk was run over a list in brackets and not over their items, and the compiler copied each as it came (`3 5`). Found as a WRONG by the first fuzzer's own generator on this tree, in the measurement above (seed 3000017, the 18th program): a WRONG on main since step 13a | Refused, D76's walk over an `anon`'s items (checker.ts; **D320**; 7400 to 7402, 7403 what stays in) |
| T781 | An empty method with no signature, `method add { }`, is the object to perl where a list is wanted (its unpacking of `$self` is its last statement): `say("each ", $o->add)` prints `each A=OBJECT(0x...)`; the language printed `each `. With a signature, and for a sub, it is the empty list. Found as a WRONG by the typed generator, seeds 4001046 and 4004733 | A fault where a list is wanted, for nothing and for one value as perl (codegen.ts, `genSub`; **D321**; 7404, 7405) |

Both are the builder's defaults, Stevan's to overturn. Each was reduced
by hand (the reducer reads the `# io:` line now). The other kept files
were the tool's own: seed 4002038, a CRASH, was a program whose
`ADJUST` doubled a string at each object, out of memory under the cap
at one point and without it at another (a run out of memory is now set
aside, and a method's string kept short); and the first typed runs met
programs that read `rand` unseeded and a program's own `exit 2`, both
mended in the tool before the long runs.

### Totals

Two workers, on a machine another agent was loading; each run on fresh
seeds, each with the fixes before it in.

| Run | Seeds | Programs | Runs judged | SAME | LOUD | UNJUDGED | WRONG | WARNS | CRASH |
|---|---|---|---|---|---|---|---|---|---|
| Measurement, the first fuzzer as it was | 3000000 + 400 | 400 | 2,930 | 304 | 2,607 | 18 | 1 (T780) | 0 | 0 |
| r1 | 4000000 + 6,000 | 6,000 | 18,903 | 5,602 | 13,203 | 95 | 2 (T781) | 0 | 1 (the tool's) |
| r2 | 4100000 + 8,000 | 8,000 | 25,446 | 7,415 | 17,895 | 136 | 0 | 0 | 0 |
| r3 | 4200000 + 8,000 | 8,000 | 25,240 | 7,449 | 17,651 | 140 | 0 | 0 | 0 |
| r4 | 4300000 + 8,000 | 8,000 | 25,153 | 7,482 | 17,545 | 126 | 0 | 0 | 0 |
| **All** | | **30,400** | **97,672** | **28,252** | **68,901** | **515** | **3** | **0** | **1** |

UNJUDGED is perl out of memory or running away (most from the risky
generator, as before), perl not ending, and twice perl killed by a
signal 11 (a crash of perl's own, T194's kin, not looked into further).
The first runs (`first_run`): r1 2,975 SAME of 6,000, r2 4,023 of
8,000, r3 4,030 of 8,000, r4 3,980 of 8,000. r4 had the generator's
last templates (`@ARGV` and `%ENV`, objects sorted by their methods, a
`die` in a method). The commonest refusals left are D77's (a loop
whose block can change a scalar its list names, about 2,500 in r1) and
D76's: the names chosen again do what they are for.

### What it still cannot see

- **A fault or a refusal stricter than it need be.** A LOUD run is
  checked only up to its fault, and a refusal not at all; the typed
  generator makes LOUD rare but does not make a strict rule visible.
- **Where the typed generator's kinds are its own guess.** It never
  makes a string that is a number where a number is wanted, a float at
  2^53, a big integer, a character past ASCII, or a hash's order
  printed (D27); those are the risky generator's, and the risky
  generator knows nothing of classes, files or matches.
- **Deep recursion, `__SUB__`, a sub calling a later one** (no call
  cycle, by construction), roles (17b), `s///` and `split` (step 20),
  `localtime` (22d), file tests (21c).
- **perl's own bugs** where the language is right (T194, T569, T570,
  T603): a WRONG there needs a reading by hand, and none was met.
- **Thirty thousand programs is still few**, and the last 24,000 found
  nothing: the easy finds of the features since 17a are gone, not every
  find. Both finds came in the first 5,000 programs after a generator
  was new to an area: a new template finds, more seeds of an old one
  rarely do.

## How to run it

    python3 docs/briefs/fuzz/run.py FIRST COUNT [--jobs N] [--out DIR] [--stop]
    python3 docs/briefs/fuzz/gen.py SEED            # one program, to read
    FUZZ_MODE=typed python3 docs/briefs/fuzz/gen.py SEED   # or risky, ctx
    python3 docs/briefs/fuzz/reduce.py FILE         # a find, made small
    python3 docs/briefs/fuzz/breakages.py [FIRST [LIMIT [N,N,...]]]

`run.py` takes the seeds FIRST to FIRST + COUNT - 1, two workers by
default (the machine is shared), and writes into DIR (`build/fuzz`):
`finds/VERDICT-SEED.pl` for every WRONG, WARNS and CRASH, the program as
it ran with the verdict on its first line, and `totals-FIRST.json`. With
`--stop` it stops at the first WRONG or CRASH. It needs perl 5.42 as
`CURLY_PERL`, Node, and `cc`.

- **`gen.py`** writes a program from a seed: file variables of every
  kind (Int, Num, numeric and other strings, booleans, undef, array and
  hash references, scalar references, closures), named subs with every
  kind of parameter and default and every kind of ending (a value, a
  list, nothing, a `return ... if`), and statements: `say`, `print`,
  `printf`, assignments with every assigning operator to scalars,
  elements, chains and through scalar references, list and slice
  assignments, `++` and `--`, `push` to `splice`, `delete`, `chomp`,
  `chop`, `if`/`elsif`/`else`, `unless`, C-style `for`, `foreach` and
  `for` over every kind of list, `while` and `until`, labels and
  `last`/`next`, bare blocks, statement modifiers (`if`, `unless`,
  `for`, `while`, `until`), `try`/`catch` with `die` of strings and
  references, heredocs, `warn`. Expressions: every operator, the
  builtins, interpolation of every shape the lexer takes, `q qq qw`,
  `map`/`grep`/`sort` (blocks that print, sort blocks that are no
  order), `join`, `reverse`, `sprintf`, `keys`/`values`/`exists`, the
  whole container through a reference, slices, calls through
  references, `__SUB__`. It leans on what has found WRONGs before: a
  name a statement has used already is chosen again more often than
  not (`pick`), so a variable is read and changed in one statement;
  assignments and steps stand inside expressions; fourteen templates
  put known meeting places down whole (an element stored by an index
  that assigns, a closure over a loop's variable and a later store, a
  reference and the array it is to, a sort that counts, numbers at
  2^53 and 2^63). A third of the programs are dense: forty statements,
  no loops, every one reading and changing what the last did. Every
  loop is counted by a variable nothing else touches (T131), nothing
  large is built (T351, D46), a sub calls only the subs before it, a
  closure is assigned once, and a hash's order is never printed (D27).
- **`front.ts`** is the driver's passes in one Node process per worker:
  a program is lexed, parsed, resolved, checked and generated there, and
  `run.py` links the C with one runtime built at the start.
- **`run.py`**: a refusal is counted by its message, and the statement it
  names is taken out (a declaration is kept, with a value nothing
  refuses) and the program asked again, up to 40 times; a fault is
  counted by its message, the statement it names taken out and the
  program run again, up to 12 times. Each run is judged by
  `t/census.py`'s judge, under the knobs of `t/knobs.sh`, perl run plain
  under two hash seeds, with these additions: a fault after the program
  wrote to stderr is LOUD when stdout and stderr are each the start of
  perl's; perl's address of a reference is read as any address, and
  where perl's output moves (an address used as a number) a fault is
  LOUD if what it printed is the start of what both of perl's runs
  print; perl's `Deep recursion` warning is set aside (D67); perl run
  out of memory or not ending is UNJUDGED. perl and the program each
  get 1 GB of memory and 1 MB of output. **WARNS** (perl warns, the
  program is silent) is a finding, as WRONG is.
- **`reduce.py`** takes lines and whole blocks out of a find while its
  verdict stays.
- **`breakages.py`** breaks the compiler and the runtime three ways and
  runs the fuzzer on each until it finds the breakage.

## Broken on purpose

`python3 docs/briefs/fuzz/breakages.py 900000 600`, each breakage put
in, the fuzzer run from seed 900000, the file put back:

| Breakage | Seen after |
|---|---|
| Operand order: the right operand of an arithmetic or comparing operator worked out before the left (codegen.ts, `binary`) | 70 programs |
| A slice off by one: a slice of an array drops its last index (rt.c, `rt_list_add_slice`) | 2 programs |
| A late read made early: a variable copied into a temporary where it is written, not read when its operator runs, D14 (codegen.ts, `var`) | 91 programs |

## What it found

| | What | Done |
|---|---|---|
| T600 | A sub called for nothing that gives back a range: perl makes it a flip-flop, which works out its left end and may stop there, and compares a constant end with `$.` and warns; `(LIST) x N` and `reverse` there work on one value. Found as a WARNS by seed 1001211 (`Use of uninitialized value $. in range (or flip)`) | A fault as the sub begins to give it back (D245; 5701 to 5703) |
| T601 | A sub called for nothing that gives back a sort: perl skips it, its block never run; and a call among what it gives back is for nothing too. Found by hand, looking round T600 | Agreed with (D245; 5700) |
| T602 | An index or key of a chain that changes what holds the container before it (`$v->{f()}` with `f` assigning `$v`, `$a[0][f()]` with `f` assigning `@a`): perl has taken the container and holds no count on it, so it reads undef from a freed one or dies (`Modification of a read-only value attempted`). Found as a WRONG by seed 1002315, reduced by `reduce.py` to 12 lines | Refused (D246; 5720 to 5731, and 5704 for what stays in) |
| T603 | `$v ? (7) x 1 : 0`, and a list repeated by 1 after `&&`, `\|\|` or `//`: perl 5.42 folds the repeat away as it compiles and a jump past it lands on the wrong op, printing garbage or running out of memory. Found as a WRONG by seed 1004968 (perl ran out of memory where the program printed `1.5`), reduced to 6 lines | Refused (D247; 5732 to 5739, and 5705 for what stays in) |

## Totals

Two runs, two workers each, on a machine other agents were loading
(load 12 to 21 on four cores): overnight, seeds 1000000 to 1006899, and
again the next morning on the tree with D245 to D247 in it, seeds
2000000 to 2002299.

| | Programs | Runs judged | SAME | LOUD | UNJUDGED | WRONG | WARNS |
|---|---|---|---|---|---|---|---|
| Overnight, counted (`totals-*.json`) | 5,900 | 40,923 | 4,209 | 36,374 | 334 | 5 | 0 |
| Overnight, seeds 1001000 to about 1001840, from its log (it was stopped before totals were written as it goes) | about 840 | about 6,440 | 584 | 5,826 | 26 | 0 | 4 |
| The morning after | 2,300 | 16,612 | 1,774 | 14,746 | 91 | 0 | 0 |
| **All** | **about 9,040** | **about 63,975** | **6,567** | **56,946** | **451** | **5** | **4** |

A program is one seed; a run is that program compiled, run and held to
perl once, after each repair (about seven a program). Of the 8,200
programs counted, 6,380 were refused as first written (22,743 refusals
in all, under 78 messages, the commonest D77's and D76's) and 1,822
compiled at once; one was given up on. The faults came under 678
messages, the commonest `not a numeric string` (8,915), `undef where a
string is wanted` (8,254) and `undef where a number is wanted` (5,933).
UNJUDGED: perl ran out of its 1 GB (259), wrote past 1 MB (105), did
not end in 15 seconds (60), or printed an address used as a number (1).

**The rate**: the morning's run did 2,300 programs in 62 minutes, 37 a
minute, 4.4 runs a second; overnight 21 a minute. Thirty thousand
programs would have been thirteen hours of it. Nearly all the time is
`cc` over the program's C and the three runs.

**The finds, by class**:

- WRONG, 5: two real, seeds 1002315 (T602) and 1004968 (T603); three
  the judge's own (1003254, 1003333, 1003873), each a program that
  faults where perl carries on for ever or until its memory is gone
  (T131: a `push` onto an array an outer loop is over; `__SUB__` called
  on without end), which the judge took for output perl does not have
  because perl was stopped before it wrote it. The judge now asks first
  whether perl ended (UNJUDGED), and the three are that or LOUD.
- WARNS, 4: three real and one trap, seeds 1001211, 1001791 and 1001838
  (T600); one perl's `Deep recursion` warning (1001301), which D67 sets
  aside and the judge now does.
- UNJUDGED kept to look at, 1 (1000203): an address used as a number,
  where the program had faulted first.
- CRASH (the compiler's own fault, the C not compiling, exit 2), none.
- T601 was found by hand, looking round T600.

The morning's run, an hour on fresh seeds with every fix in, found
nothing, and every file of the overnight run's `finds/` was run again
under the compiler as it is: the two WRONGs are refused (D246, D247),
the three WARNS fault (D245), the rest are as said above.

## What it does not cover

- **Most of what a program does after its first fault or refusal.**
  Only one program in five compiles as written, and about nine runs in
  ten end in a fault; what is held to perl is then only what was
  printed before it. A tenth of the runs, 6,567, ran to their end and
  were compared whole. So the fuzzer finds a program that prints what
  perl does not, and cannot see a fault or a refusal that is stricter
  than it need be at all.
- **Steps 17a on** (classes, fields, methods): this branch was cut
  before them, and `gen.py` writes none.
- **Where perl does not end or runs out of memory**, 451 runs: nothing
  is learned from them. The generator still writes a few (a `push` in
  a loop inside a loop over the same array).
- **Nine thousand programs is few.** Each real find took a thousand
  programs or more to meet; an hour with nothing says the easy ones
  are gone, not that none is left.
- Programs over about 200 lines, and subs that call later subs or
  themselves by name (no call cycle, by construction), so deep
  recursion only through `__SUB__`.
- A hash's order (never printed: D27 makes it the one place a program
  may differ), `each`, and a hash handed to a sub that is not `%opts`.
- Characters past ASCII beyond two literals, `uc`/`lc` of them, and
  `use open`'s layer beyond being there or not.
- stdin, files, the environment, `exit`: not in the language.
- Faults are repaired, not explored: a program that faults has the
  statement taken out, so what follows a fault is tested only in the
  next run.
- The generator knows the types of variables roughly, so about five of
  six runs fault; a fault is checked (what was printed before it must
  be the start of what perl prints), but checks less.
