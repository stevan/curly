# Step 26's evidence: what annotating real programs showed

Written 2026-12-05, from main at `0ddc995d`, to be read when step 26 starts. It
decides nothing and builds nothing. Where it says *candidate*, the thing needs its
own proposal (CLAUDE.md, "Propose before building"); the compiler and runtime
were not touched. Oracle throughout: perl 5.42 (`$]` is 5.042000).

Every claim carries one of three marks, because the evidence is of three kinds:

- **[run]** I ran it, or reran it on 2026-12-05; the output is in `results/`.
- **[agent]** an annotating agent's report, read in `logs/` and spot-checked, not rerun.
- **[read]** my reading of the documents, not a run.

## Read this first

1. **The types are sound, and they do what the documents say.** Across the five
   ports, `CURLY_TYPE_CHECK_ALL` ran every typed place, the proven ones too, and
   found no `internal:` failure (`results/check-all-knob.txt`) [run]. No program
   that ran printed what perl doesn't. Each annotated file, erased, prints what
   perl prints [run].
2. **They catch real mistakes, at boundaries, and mostly earlier than untyped
   Curly would.** Of 37 injected bugs, 16 ran on silently untyped (wrong output,
   or the same output with a broken contract); types stopped 12 of them. Two of
   those twelve stop code perl runs correctly, by design (D367). The four they
   missed are three errors with the right types (a record-key typo,
   `Predicate.not` without its negation, `sum` multiplying) and a missing `!!`
   that the tests' callbacks, being comparisons, make harmless [run]. They also
   found one real defect in 3,656 library lines (`grey-stream`'s `has_next`
   returns a count). That is a small yield from mature, well-tested code, and I
   would not extrapolate from it.
3. **What costs is not what I predicted.** I expected the numeric ports to hit
   `Int`/`Num` and container invariance at once. They barely did. Class code hit
   five things instead, ranked in Part D: no union (about 90 declarations left
   untyped), no "returns nothing" or list (at least 35 methods), typed fields
   against the library's own validation (11 weakened), `Maybe` spreading from
   fields that are set in `ADJUST` (about 14), and a typed place made through
   `$class->new` that faults only in a path no test runs.
4. **Step 26 as outlined touches none of those five.** It is performance, and
   turning D15's and D18's faults into refusals. Its payoff is still unmeasured.
   What it starts from, counted in the C these ports compile to: 1,052 typed-place
   call sites, 694 of them proven (skipped as the program runs, but the call is
   still emitted), 358 tested as it runs, and 285 `returns` checks that always run
   [run].
5. **Decide before step 26, not in it.** Several of the gaps change what the
   checker can prove (a union, a function type, "nothing"). Step 26 builds on what
   a type means. Part G lists what I would settle first, cheapest first.

Two things to act on whatever step 26 does: **`curlyc --erase` silently cuts its
output at 64 KiB when stdout is a pipe** (Part F), and **two syntax messages
suggest something the next message refuses** (Part B, item 6).

## How to use this at step 26

The files here are a regression harness as well as a record. The 37 mutants and
the 760 annotation sites are a fixed, perl-refereed set. After step 26 removes
tests, `./setup.sh`, then rerun the tools into a second results directory and
diff it against `results/`:

- `check-all-knob.txt` must still show `internal: failures 0` (a removed test was
  needed if it does not).
- the mutant tables must not get worse: a mutant that was REFUSED or TYPE-FAULT
  must stay so (a mutant that moves to SILENT-WRONG means a test was removed that
  held a value).
- `proven-tests.txt` is the before: the tested column and the returned column
  should fall, the proven column should become calls that are no longer emitted.

## The model that explains most of it

A type is the value's runtime tag (D367). A check is made at a *place*: a typed
variable, a parameter, a field, a sub's `returns`, and a container's stamp (D374,
D377). The checker proves what it can from the tree (D368), and the rest is tested
as the program runs. A fault is not an exception: `try` does not catch it (D13,
D12). Erased, the program is Perl (D365), so perl is the referee.

Almost everything below is one of three things: **the tag and the programmer's
sense of the value disagree** (`2 ** 10` is a Num; a string from `keys` is a Str),
**a place cannot be named** (no union, no "nothing", no function type), or **a
check that perl would have let a program catch is a fault** (a type in front of a
library's own `die`).

```
 untyped caller                          typed class
 ──────────────                          ──────────────────────────────────────────
 $s->take("3")  ───────── fault ───────▶ method take (Int $amount)           [F7]
 Predicate->new(f => [])─ fault ───────▶ field CodeRef $f :param              [F2]
                                         ADJUST { die ... unless CODE }  ← never reached
 Vector->initialize(5)                   $class->new(shape => [ ... ])
   └ class chosen as it runs ──────────▶ field ArrayRef[Int] $shape           [F4]
                                         [ ... ] is made with no stamp: a fault in the
                                         one path no test runs
                                         typed-to-typed calls: proven, 694 of 1,052
                                         call sites (the call is still emitted)
```

---

## Part A. What was done

| | what | size | where |
|---|---|---|---|
| B | ergonomics review: 38 probes, one per claim | 38 programs | `probes/`, `probes.py`, `results/ergonomics-probes.txt` |
| C | six procedural examples annotated by me, then 10 bugs injected | 6 programs, 145 sites | `procedural/`, `mutate.py`, `results/mutants-procedural.txt` |
| D | five class ports of grey-static annotated by four agents, then 27 bugs injected | 5 ports, 3,656 library lines, 760 sites | `ports/`, `logs/`, `mutate_cls.py`, `mutline.py`, `results/` |
| E | step 26 read against all of it, and its baseline counted | 5 ports | `proven.sh`, `results/proven-tests.txt` |

**Method for D.** Four agents each annotated a port in place, from a neutral brief
(`BRIEF.md`): annotate the library as a careful programmer who wants the checker
to catch as much as it can; keep the line count; fix each refusal in the order
FIXED-ANNOTATION, WEAKENED, REWRITTEN; log each distinct problem with a cause.
`curlyc --erase` is the exact census of annotations (the characters it blanks
are the annotations), and perl on the erased file referees the result.

**What I checked of the agents' work** [run]: each port compiles from the committed
patches and prints perl's expected output (`./check.sh NAME`, from a workspace
that `setup.sh` rebuilt, 11 files byte-identical to what the agents wrote); the
test sections are byte-identical to the originals; the erased files run under perl
5.42 and print the expected output (`results/erased-under-perl.txt`);
`CURLY_TYPE_CHECK_ALL` is clean. I reproduced
two of their findings by hand (the `grey-vector` fault in an untested path, and
`grey-stream`'s `has_next: 2`), and the `role` experiment (Part D, F1). The rest
of each log is **[agent]**.

**Coverage** (`results/census-ports.txt`, `census-procedural.txt`) [run]. "Weak" is
a bare `ArrayRef`, `HashRef`, `CodeRef` or `Any`: it says what kind of thing and
nothing of what is in it.

| port | library lines | sites | weak | subs/methods | with `returns` | fields | typed |
|---|---:|---:|---:|---:|---:|---:|---:|
| grey-util (no test marker: the whole file) | 114 | 29 | 2 | 21 | 14 | 3 | 0 |
| grey-functional | 150 | 30 | 0 | 22 | 16 | 7 | 0 |
| grey-vector | 885 | 346 | 21 | 128 | 117 | 3 | 2 |
| grey-stream | 1,026 | 145 | 7 | 110 | 66 | 86 | 49 |
| grey-executor | 1,481 | 210 | 27 | 138 | 60 | 78 | 61 |
| **ports** | **3,656** | **760** | **57** | **419** | **273** | **177** | **112** |
| six procedural examples (whole files) | 374 | 145 | 15 | 20 | 14 | 0 | 0 |

By type, the commonest (the census prints each port's 14 commonest, so the tail
is cut): `Int` 131 sites (17%), `Num` 89 (12%), `Maybe[..]` 51, `Str` 39, `CodeRef`
32, `ArrayRef` 22. `Int` and `Num` are 165 of vector's 346 sites (48%), 43 of
executor's 210 (20%) and 9 of stream's 145 (6%).

---

## Part B. The ergonomics review (the first question)

Asked: read the type additions like a Perl programmer who has written a lot of
TypeScript, and say what would be common friction. These are the claims, each now a
small program in `probes/` run through `curlyc` and, erased, through perl
(`results/ergonomics-probes.txt`) [run]. Nothing here prints what perl does not;
every case is a refusal or a fault.

**1. `/` and `**` give a Num, so they fault into an `Int`, even when the result is
whole** (`e1a` to `e1e`). `my Int $size = 2 ** 10;` faults ("was given a Num");
`half(10)` in a `returns Int` sub faults; `my Int $k = int(10 / 4);` is fine. perl
prints 1024 and 5. The tag is perl's own (it is an NV), so the rule is principled,
and few Perl programmers know it. It compiles, because `int()` and `abs()` are
statically `Num` yet can hold an Int, so the checker tests Num into Int as it runs
(D368, T947). I suggested splitting out a "definitely Num" and refusing it at
compile time; **I have not tried it** [read].

**2. `returns` is one scalar in every context** (`e2a` to `e2e`). `return (1, 2)` and
`return @l` are refused. The trap is `sub is_num(Str $s) returns Bool { return $s =~
/^\d+$/ }`: it works in a ternary, then `say "[", is_num("ab"), "]"` faults "gave
back nothing", because a failed match is an empty list in list context, where perl
prints `[]`. It passes happy-path tests. `!!(...)` fixes it. `scalar(...)` is
refused with "scalar names an array", which is a true message and no help here.

**3. Declare-then-assign is refused, and assignment narrows nothing** (`e3a` to
`e3f`). `my Int $n; if (...) { $n = 1 } else { $n = 2 }` is refused (D369);
`my Maybe[Int] $n; $n = 5; my Int $m = $n;` is refused too. A field is not narrowed
by a test of it (D392) and the message names the fix (copy it into a `my`, `e3d`).
One inconsistency: a file-level `Maybe[Int]` that a sub writes is **refused when
read into an `Int` at the top level** (`e3f`, D391) but **compiles, and is tested
as it runs, when read inside a sub** (`e3e`). The same code gets a different
outcome by where it sits.

**4. Containers are invariant, and "typed place" depends on position** (`e4a` to
`e4d`). `mean(ArrayRef[Num])` refuses `\@counts` from a `my Int @counts` (D377).
`total("a", [1, 2])` works; `total(uc("a"), [1, 2])` and a `?:` around the literal
fault "array has no type". Wrapping an earlier argument in a call changes how a
later literal is made. TypeScript's arrays are covariant; the suggested fix here
is a copy, which costs O(n) and changes aliasing.

**5. Anything that comes from text is a Str** (`e5a` to `e5e`). `keys`, `split` and
a capture into an `Int` fault at first use. With no keys the loop never stores, so
a test with an empty hash passes (`e5d`). One good surprise: `int("abc")` faults
"not a numeric string" where perl prints 0 and warns (`e5e`), so `int()` and `+ 0`
are checked parses, and the workaround is safe.

**6. The type language is small, and the errors for its edges are weak** (`e6a` to
`e6k`). No union, alias, generic, tuple, record, function type (D389) or nested
container (D379). `Int|Str` and `Int?` say "after the type Int comes the variable
it is the type of, found '|'", which describes the parser's state and not the
mistake. The same mistake with `@` gets a good D379 message (`e6d`) and with `%`
the generic one (`e6c`). `number` is not corrected to `Num`; `: Int` says
"expected '{'" and never mentions `returns`. **New in the rerun: two suggestions
are themselves refused.** `Int[]` is told to write `Int[Int]` (`e6e`) and
`CodeRef[Int => Str]` to write `CodeRef[Int]` (`e6h`), and the compiler answers each
with "Int holds nothing a type says" (`e6k`, `e6j`).

**Smaller.** `Bool` is strict: `return $n % 2` is refused, with a good message
(`e7a`). A typed sub that falls off its end faults only when that path runs
(`e7b`), where TypeScript reports it at compile time. `sub add(Int $a, Int $b)`
is refused (`e6i`); the rule is not about types, and it is the first thing a
TypeScript hand writes.

**The cheapest wins are in the messages**, which need no decision because they
change no semantics: a did-you-mean for `number`, `|`, `?` and `:`; a `%` message
to match the `@` one; stop suggesting `Int[Int]` and `CodeRef[Int]`; a hint on the
*runtime* `Num`-into-`Int` fault (the compile-time refusals already carry
`int(...)`); and for `scalar(...)` in a Bool sub, `!!`. The two compile-time
refusals in items 1 and 2 (a doomed `/` into `Int`; a trailing `=~` in a Bool sub)
change what compiles, so they need a proposal.

---

## Part C. The procedural experiment

Six of the project's own examples (`gcd`, `binsearch`, `stats`, `wordfreq`,
`pqueue`, `inventory`) annotated by me as fully as the language allowed, knowing
the documents; patches in `procedural/`. All six match perl [run].

- 14 of the 20 named subs got a `returns`. Five of the other six return lists,
  and one is void. I rewrote `words` to return a ref so it could be annotated:
  the program changed to fit the type [run, from the patch].
- The two programs built from closures and hash records (`pqueue`, `inventory`)
  carry 14 weak annotations in 50 (`HashRef` records, `CodeRef` closures). Records
  cannot be typed without becoming classes.
- Three of the six failed on the first try, all on seams Part B names: `/` into an
  `Int` at three sites, a typed-array read through `?:`, `keys`
  into an `Int`. My friction count is understated, because I had read the
  documents by then.
- Annotating six correct programs found no real bug, as it should. The value is
  in guarding later changes.

Ten bugs injected into the original and the annotated copy (`mutate.py`):

| mutant | untyped | typed |
|---|---|---|
| midpoint, rounding forgotten | wrong output | TYPE-FAULT (`$mid` is Int, given a Num) |
| `lcm` loses a factor | wrong output | TYPE-FAULT (returns Int, gave a Num) |
| heap parent, rounding forgotten | same output | TYPE-FAULT |
| typo in a record key, on a write | wrong output | **wrong output** (no record type) |
| typo in a record key, on a read | fault | TYPE-FAULT, at the read |
| `\@a` where a list is wanted | fault | TYPE-FAULT |
| swapped arguments | fault | REFUSED |
| a word stored in a count hash | fault | REFUSED |
| `-1` became `undef` | fault | REFUSED |
| string where a quantity goes | fault | TYPE-FAULT |

The record-key typo is silent either way, and in code shaped like this it is the
commonest data bug. Of the 10, untyped Curly already stopped 6 (D15 does a lot of
the work). Types turned 3 of those 6 from a fault into a compile-time refusal, which
is the strongest value: the untyped version fails only if that path runs with that
data.

---

## Part D. The class ports

**Result per port** (`BRIEF.md`'s check, all [run]): each is OK, the test section is
untouched, and the line count is unchanged. The agents used 5, 11, 8 and 23
`check.sh` runs for util/functional, vector, stream and executor.

### What the annotations caught: 37 injected bugs

Each mutant is one edit made to both the original and the annotated file; the
outcome of each is compared (`mutate.py`, `mutate_cls.py`, `mutline.py`; the
listings are in `results/mutants-*.txt`) [run].

| untyped outcome | n | stopped by a refusal | stopped at the typed place | unchanged |
|---|---:|---:|---:|---:|
| wrong output, exit 0 | 9 | 2 | 4 | 3 |
| same output, a contract broken | 7 | 2 | 4 | 1 |
| already stopped (fault, die, or a hang) | 21 | 9 | 11 | 1 |

- **Wrong output (9): types stopped 6.** The 3 they did not stop are
  `Predicate.not` forgetting its negation, `sum` multiplying, and the record-key
  typo: errors with the right types.
- **Same output (7): types stopped 6, and two of them are code perl runs
  correctly.** One is the mutant I labelled CORRECT, an old-style `1` for true in
  a `Bool` method; the other is a numeric string `"3"` into a `Num`. Both are
  D367's strictness, working as designed. The other four are real contract
  violations (a fraction used as an index, which perl silently truncates; a count
  returned as a `Bool`; a raw error string returned as a `Bool`; a `Num` where
  an `Int` index goes). The one they missed is `Predicate.test` without its `!!`:
  its callbacks are comparisons, which are Bools already, so no value in the tests
  breaks `returns Bool`.
- **Already stopped (21): the types moved the stop.** 9 became compile-time
  refusals and 11 faults at the call or the typed place, with a message that names
  the parameter. One of the 9 was a hang (`has_next` returning the value, which
  never ends). This is real but modest value: the program was going to stop anyway.

**Caveats that matter.** I wrote the mutants after the annotations, so they are a
sample of type-shaped bugs, not an estimate of what share of real bugs types catch.
The annotators knew the language and were told to want the checker to catch as
much as possible; a typical adopter would annotate less, or worse.

### What went wrong, ranked

"Declarations" is how many were left untyped or weakened for that reason, by the
agents' own counts [agent]. "Bad" is my judgement of severity, which is not the
same as count.

| # | finding | declarations | bad |
|---|---|---:|---|
| F1 | no union, no common type for "one of these" | about 90 | high count, mostly harmless |
| F2 | a type in front of the library's own `die` | 11 weakened, 6 more in conflict | **design tension** |
| F3 | no "returns nothing" or list | at least 35 methods | a typed parent forces its children |
| F4 | typed place made through a dynamic class | 2 weakened | **the only one that bites silently** |
| F5 | `Maybe` spreads from fields set in `ADJUST` | about 14 | small rewrites avoid it |
| F6 | no function type | 32 `CodeRef` sites | ceremonial |
| F7 | strictness at the public boundary | 0 declarations, many callers | by design (D367) |
| F8 | no type for "the class this was called on" | 3 | cheap |
| F9 | a handful of one-offs | a handful | cheap |

**F1. No union.** `grey-vector` has 25 `$other` parameters that take a tensor, a
scalar object or a plain number; 9 `$shape` parameters take `3` or `[3]`; `$initial`
and the field `$data` likewise (36 in all). `grey-stream` has 25 parameters that take
"a code ref or a Function/Predicate/Consumer object" and 20 sites that take "a Source
or an Operation::Node", two unrelated classes with the same `next`/`has_next` (45).
`grey-executor` has about 8. The agents left them all untyped.
*The class-shaped half has an answer today, and I ran it.* Declaring
`role Stream::Pull { method next; method has_next returns Bool; }`, with `:does` on
the two classes, lets all 20 of stream's source sites take `Stream::Pull`: 21 lines
changed, the line count unchanged, output identical to perl's, `CURLY_TYPE_CHECK_ALL`
clean (`ports/grey-stream-role.patch`, `results/stream-role-experiment.txt`) [run].
It needs both classes to be yours to edit, and it is a rewrite, not an annotation.
The callable-or-object half (25 sites in stream) has no answer: a `CodeRef` is not
a class. vector's tensor-or-scalar-or-plain-number has a number in it, which no role can take.

**F2. A type in front of the library's own `die`.** These libraries validate their
constructors with `ADJUST { die ... unless ref $f eq 'CODE' }` and their tests feed
bad values on purpose and print the message caught. A typed field pre-empts that:
a literal bad value is refused at compile time, and a variable is a fault, which
`try` does not catch (D13). All 7 `field CodeRef $f` in `grey-functional` stayed
untyped; stream's `$array`, and executor's `Promise::$executor` and two
`$scheduled_executor` parameters, the same. The refusals were right about the
value; for these programs the contract is "a catchable `Error`", and a type cannot
say that. Six more stream `$f` fields kept their type, and would be refused by the
sister file's tests (`grey-functional` feeds them exactly these). D13's own note
says where this wants to go: "a fault ending the task it happened in, not the
program, with a supervisor told", with concurrency (step 29).
*The rule the agents arrived at:* type the place or validate it, not both.

**F3. No "returns nothing", no list.** `returns` is one scalar (D368, D373, T951).
`method accept($t) { $f->($t); return }`, `to_list`, `flush_buffer`, `collect_all`
and about 14 of stream's result methods can carry none. That is at least 35
methods across the ports. The cost spreads through a class: a child that returns
nothing blocks its parent's `returns`, because a class keeps every declaration it is
under (D385). Executor's `ScheduledExecutor::tick` and `run` cost the parents
`Executor::tick` and `run` their `returns`. On a scratch copy, `return;` to `return
undef;` at two places kept both annotations and the output [agent]. The cause of
the refusal is a good one: erased, `return;` gives `()` in list context, which is
not what `returns` promises, so the rule keeps the typed meaning equal to perl's
(D2). Where it did work, it worked well: `has_next returns Bool` on the abstract
`Stream::Source` then held all 20 declarations under it, and that is how the
`has_next` defect below was caught.

**F4. A typed place made through a dynamic class.** This is the one that does
harm quietly. `grey-vector`'s `Vector->initialize` ends in `$class->new(shape =>
[ ... ], ...)`. The `[ ... ]` is made where the class is not known, so it has no
stamp, and the field is `ArrayRef[Int]`: a fault, "an ArrayRef whose array has no
type". The same shape in `construct($shape)` called as `__CLASS__->construct(...)`.
The annotation **passed `check.sh`**, because the tests do not run
`Matrix->shift_horz`, `copy_row` or `Matrix::binary_op`; a probe that does faults on
code perl runs correctly (reproduced by me [run]). Weakening to a bare `ArrayRef`
is the whole fix. I know of no compile-time answer: the callee is not known, and
refusing the literal would refuse untyped callees too. An annotation can make a
working program fault in a path nobody tests. Two more annotations passed the
suite and were wrong, both the agents' own: stream's `BiFunction::and_then
(BiFunction $g)` (`$g` is a Function; the tests never call it) and executor's
`unsubscribe(Flow::Subscription $s)` (a sibling program's test passes undef)
[agent]. Three of 760 sites, found only by probes. Adoption wants tests first.
The field fault also names the field's declaration line, not the `new` that passed
the array (a parameter's names the call), which makes it harder to find.

**F5. `Maybe` spreads from fields.** A typed field needs a default or `:param`
(D369), so a field set in `ADJUST` must be `Maybe[T]` or untyped; a field is not
narrowed (D392), so reading it as `T` is refused; the `Maybe` then spreads into the
`returns` of every method that returns it and every caller. executor has about 12
such fields (`status`, `time`, two `$executor`s, `total_sources`, three
`downstream_subscription`s...), and two callers took `my Maybe[Num] $now`. Cheaper
fixes exist and were not taken, because the brief preferred WEAKENED to REWRITTEN:
a default (`field Str $status = 'in progress';`), or a `my` copy and a test. **This
finding is partly an artifact of that brief**; a determined annotator would leave
fewer.

**F6. No function type.** 32 `CodeRef` sites say it is a sub and nothing of what
it takes or gives, and `$f->(...)` is `Any`. They check nothing the first call would
not. The wrapper-class style of grey-static (`Function`, `Predicate`, `Consumer`
are classes) gives function types for free where it is used: a bare sub where a
`Predicate` goes was stopped at the call (`grey-functional` mutants). D389 deferred
this "proposed on its own when one does ask"; this is a program asking.

**F7. Strictness at the public boundary.** A typed API of numbers refuses what Perl
callers hand it: `->take(10 / 2)` (a Num), `->take("3")` and a captured `"4 files"`
(a Str), `ops_add($x, "3")`, `skippable => 1` into a `Bool` field. perl runs all of
them. This is D367, working as designed, and it is the cost of the tag rule: the
caller writes `int($n / 2)`. It matters here because it is where typed code meets
untyped code, which is every program during adoption. If step 26 also *refuses*
`Str` in arithmetic (it names D15's faults), this grows. If it only reports faults
it can prove, it does not. The outline does not say which [read].

**F8. No self type.** `Vector->initialize` is typed as `Tensor`, the class that
declares `returns Tensor`, so three `returns Vector` became `returns Tensor` [agent].

**F9. One-offs.** A reference to a typed scalar is refused (D370), and there is no
`ScalarRef[Int]` (a shared mutable counter). `while (my CodeRef $f = shift @q)`
stores the final undef into the typed variable and **faults at run time with no
compile-time warning**; the fix is `Maybe[CodeRef]`. `refaddr` is a `Maybe[Int]`.
`my T $x;` split from its assignment, read in a closure, cannot be typed. The
messages were rated clear in nearly every case, with three exceptions: vector's
"this is a Tensor" without saying the call's type came from `Tensor::initialize`,
the field fault's line, and the silent compile of the `while` loop.

### What the annotations found

- **One genuine defect, small.** `grey-stream`'s `Buffered::has_next` returns
  `@replay || $source->has_next`: the *count* of replayed items, not a Bool. After
  a rewind perl prints `has_next: 2` [run]. The abstract `has_next returns Bool`
  held it. No caller I can see depends on the count. The agent's fix, `!!@replay`,
  is the only non-annotation edit anywhere (line 280); with it the
  erased file differs from the original at that one token, and the output is the
  same [run].
- **One contract mismatch, not a failing bug.** `ScheduledExecutor::tick`
  never returns `$next` as its parent's does [agent].
- **None in vector, util or functional.** Library oddities that no type can see
  (concat's die message prints `rows` twice; `ops_fract` of 5.5 is -0.5) are not
  caused by the annotations [agent].
- **What they did well.** typed-to-typed calls cost no work, `defined` narrowing did
  what a reader would write, `Maybe[T]` receivers were accepted, a class used as a
  type before its declaration was fine, and an `Int`/`Num` annotation on a clock
  held under mutation. When `check.sh` said OK the program was right in every path
  the tests run.

---

## Part E. Does step 26 help?

Step 26 is one outlined paragraph (`PLAN.md`, "25, 26. Gradual types"): types put
to work, *removing the runtime's checks where a value's type is known, and turning
D18's fault and several of D15's into refusals*. Its scope is spread over a few
decisions: hold a proven `Int` unboxed (D367, D377, "what lets step 26 keep an
`Int` in an `int64_t`"), narrow D172's method sets, and `:repr(INT)` (D339) [read].

**The baseline it starts from** (`results/proven-tests.txt`; call sites in the C,
not how often each runs) [run]:

| port | typed-place tests | proven | tested as it runs | `returns` checks |
|---|---:|---:|---:|---:|
| grey-util | 28 | 18 | 10 | 14 |
| grey-functional | 21 | 8 | 13 | 16 |
| grey-vector | 514 | 364 | 150 | 123 |
| grey-stream | 247 | 172 | 75 | 66 |
| grey-executor | 242 | 132 | 110 | 66 |
| **total** | **1,052** | **694** | **358** | **285** |

`rt_type_test` returns at once for a proven test (`if (proven && !cx->type_all)
return;`, `runtime/type.c:73`), so step 26's first and cheapest removal is not
*emitting* the 694 calls. It needs no new analysis. The new proof work is in the
358 tested sites and the 285 `returns` checks, which `rt_type_returned` makes on
every call (it has no proven flag). **I have not classified why the 358 remain**
(a parameter from untyped callers, an element read, a field, `$class->`), and that
is the first thing to read from step 26's own output.

**Where unboxing could reach.** `Int` and `Num` are 29% of the 760 sites, but 48% of
vector's, 20% of executor's and 6% of stream's. Even in vector the storage is
untyped: `$data` could not take `ArrayRef`, because `ones` and `zeros` pass a
number [agent, reasoned from the code and not run]. So unboxed `Int` arrays are an
upper bound that class-shaped code
will not reach, and that numeric kernels will.

**Each finding against the outline** [read]:

| finding | in step 26's outline? | what would help |
|---|---|---|
| F1 no union | no | a type proposal, or the role advice |
| F2 type vs `die` | no (D13 points at step 29) | a rule and a message now; catchable faults with concurrency |
| F3 nothing / list | partly: D18's list-return fault becomes a refusal for *untyped* subs, which does not give a way to say "list" | a `returns` proposal |
| F4 dynamic class | no | advice only; no static answer found |
| F5 `Maybe` from fields | no (D392 decided against narrowing fields) | a default in the declaration, a hint in the message |
| F6 function type | no (D389: "proposed on its own") | a proposal; needs a stamp on every sub's block (D389) |
| F7 boundary strictness | it can make it worse (D15's faults into refusals) | decide first what the refusals cover |
| F8 self type | no | cheap, if wanted |
| Part B 1: `/` into `Int` | the price of the unboxed `Int` (D367) | a "definitely Num" refusal, not tried |

So: **no.** What step 26 offers is faster typed code and some earlier refusals.
Nothing in its outline addresses what slowed these annotators, and the speed is
unmeasured. The earlier suggestion stands, and the baseline above makes it cheaper:
measure before building (compile a numeric port with the 694 proven calls deleted
and time it under `make bench`).

---

## Part F. A bug on the way: `curlyc --erase` cuts its output at 64 KiB

**What**: `node bin/curlyc.ts --erase FILE | cmd` can deliver only the first 65,536
bytes, with exit 0 and no message. A 93,806-byte file came out as 65,536 [run].
Under Python's `subprocess.run(capture_output=True)` three large files gave 131,072,
65,536 and 65,536 bytes of 133,917, 127,685 and 127,645; the shell pipe cut the
first to 65,536 and delivered the second whole, the reverse of Python's. So it is
racy, and depends on timing. Redirecting to a file is
always whole. `analyze.py` and `probes.py` write to a file for this reason.

**Cause**: `bin/curlyc.ts:50` calls `process.stdout.write(...)`, and `:55` calls
`process.exit(0)` straight after. A pipe write is asynchronous; what the kernel's
64 KiB pipe buffer did not take is queued, and `exit` abandons it. In isolation,
`process.stdout.write('x'.repeat(200000)); process.exit(0)` into a pipe gave 65,536
bytes in 6 of 6 runs, and `process.stdout.write(x, () => process.exit(0))` gave all
200,000 in 6 of 6 [run].

**Who is exposed**: perl is the referee of every annotated program through this
command (D365). A truncated Perl program usually stops with a syntax error, but one
cut at a statement boundary would run and print less, with exit 0. No existing check
has hit it: none of the 798 annotated `.pl` files in the tree is over 64 KiB, and
`t/checks.py` reads `--erase` through a pipe (lines 190 and 1472) only for those
small files [run]. The first large annotated example or test will, and step 26
wants these ports annotated.

**The fix** is one line, `process.stdout.write(out, () => process.exit(0))`, shown
above to work in isolation; I did **not** apply it to `bin/curlyc.ts`, and it needs a
test with an output over 64 KiB, made to fail first (CLAUDE.md). It is a bug fix, not
a proposal.

---

## Part G. Candidates, cheapest first

Each is a candidate for its own proposal, not a decision. My recommendation is
given, and cutting is always allowed.

1. **Fix `--erase` (Part F).** A bug; no decision.
2. **Fix the messages** (Part B, last paragraph), plus the field fault's line and a
   hint for the loop's `Maybe[CodeRef]`. No semantics change.
3. **F2: write down the rule, and decide catchable type faults with step 29.** The
   rule: type the place or validate it, not both. Say it in LANGUAGE.md's types
   section and in the refusal for a field. Making a type fault catchable is a
   change to D13; D13 already says to revisit it with concurrency. *Recommend:
   the rule and the message now; nothing else.*
4. **F3: `returns` for nothing.** *Options*: (a) change nothing; the message
   already says `return undef;` and it worked on a scratch copy, so what remains is
   the cost to a class hierarchy, which D385 makes real; (b) a `returns Void` that
   forbids a caller using the value; an untyped caller still could, so the typed and
   the erased meanings could part. *Recommend (a), with the hierarchy cost named in
   the message*, and treat
   lists as out of scope.
5. **F1: advice before a type.** Document the role as the union for classes you
   control, using the stream experiment as the example. A real union type is
   machinery (every proof, the stamps and `Maybe` all grow) for a 90-declaration
   gain that is mostly weak annotations, not bugs. *Recommend: advice, then wait for a
   program that a role cannot fix.*
6. **F6: a function type (D389).** Only with a stamp on every sub's block, which
   is a cost on every program. The wrapper-class style already gives it. *Recommend
   cutting it for now.*
7. **F4, F5, F7, F8: no proposal.** F4 has no static answer (advice: do not put an
   `ArrayRef[T]` on a field or parameter fed by `$class->` code, or type the `my`
   at each site); F5 is two small rewrites; F7 is D367; F8 is cheap and rare.
8. **Part B 1 and 2: the two compile-time refusals** (a doomed `/` into `Int`; a
   trailing `=~` in a Bool sub). These change what compiles. D18's own text says
   its refusal "needs the types of step 25", which now exist.

If step 26's proposal chooses to refuse `Str` in arithmetic, F7 needs its own
decision first.

## Limits

- **Five ports from one author's style**, all well tested, annotated by four
  agents with different judgement. The mutants are mine, written after the
  annotations.
- **The brief preferred WEAKENED to REWRITTEN**, so F3 and F5 overstate what a
  determined annotator would leave. In the other direction the agents read the
  Types section in full, which an adopter would not.
- **Only what the tests reach is proven.** `CURLY_TYPE_CHECK_ALL` and `check.sh`
  speak for the executed paths; vector's tests call about 20 of 128 methods, and
  executor's never touch its Flow library (lines 669 to 1481), which the agent
  exercised through two sibling programs [agent].
- **Counts are the agents' own** where marked [agent] (F1's 36/45/8, F3's 35, F5's
  14). The census's counts [run] are exact for annotation sites and `returns`.
  The "declared types" line prints each port's 14 commonest types, so the tail
  of stream's and executor's is cut.
- `grey-util` has no `# ---- Test` marker, so the census took the whole file as
  library, including the program's own calls.
- **What is not measured**: step 26's payoff; why the 358 tests remain; whether
  adopters would write the annotations the agents did.
- The patches are against `examples/` at `0ddc995d`; if those files change,
  `setup.sh` fails at the `patch` step rather than building something else.

## Corrections to what I said earlier in this session

- I predicted the numeric ports would hit `Int`/`Num` and container invariance at
  once. They barely did; class code hit F1 to F5.
- I reported 36 of 43 `returns` for util and functional. The census had let
  adjacent one-line methods borrow each other's; the corrected figure is 30 of 43.
- I reported 13 of 46 weak annotations in `pqueue` and `inventory`; the exact
  census says 14 of 50.

## Reproduce

```
cd docs/briefs/step26-evidence
export CURLY_PERL=/opt/perl-5.42/bin/perl S26_WORK=/tmp/step26-work
./setup.sh                          # rebuilds the workspaces from examples/ and
ports/*.patch; deletes $S26_WORK
(cd $S26_WORK/vector && ./check.sh grey-vector)     # and
util_functional/{grey-util,grey-functional}, stream, executor
python3 analyze.py $S26_WORK/vector/examples/grey-vector.pl
$S26_WORK/vector/orig/grey-vector.pl   # the census
./proven.sh                         # after each port's check.sh: the baseline
python3 mutate.py                                           # round 1, 10 mutants
python3 mutate_cls.py util_functional grey-util m_util.py   # and grey-functional m_functional.py
python3 mutline.py                                          # vector, stream, executor: 15 mutants
python3 probes.py                                           # Part B, 38 probes, rewrites probes/
patch -s -o /tmp/role.pl $S26_WORK/stream/examples/grey-stream.pl < ports/grey-stream-role.patch   # F1's role
```

`setup.sh` refuses to delete a directory it did not make. The patches and mutation
specs are the only inputs; `results/` is what these commands printed on 2026-12-05.
