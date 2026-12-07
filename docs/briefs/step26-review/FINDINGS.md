# The adversarial review of step 26's proposal (2026-12-07)

A reader who did not write the proposal (`PLAN.md`, "26: types put to
work, the proposal", as rewritten on 2026-12-05) was given it, the types
as built, perl 5.42 and the compiler. It was asked for a program that,
under Q1 and Q2 as worded, behaves otherwise than it does today, and
above all one that prints what perl does not print for its erasure; or
for a claim in the text that is false, or wording two builders would
build differently.

Nothing of step 26 is built. The reader built Q1 and Q2 as worded into
a copy of the compiler (`prototype/build.py`, at `build/r26/tree`), with
the runtime unchanged. So under the knob, a proven `returns` test that
fails shows today's fault, not `internal:`. `run.sh` runs each program
four ways: perl 5.42 on the erasure, written to a file; today's compiler
with and without `CURLY_TYPE_CHECK_ALL`; and the prototype with and
without the knob. `OUTPUT.txt` is what it printed, whole, followed by
two runs of `ports.py`.

(This file was written by the session that asked for the review, from
the reader's report. The reader's harness would not let it write a
report file. The programs, `run.sh`, `prototype/` and `OUTPUT.txt` are
the reader's own. The session reran `f1-match/two.pl` and
`f2-last-call/say-last.pl` by hand and got the outputs below.)

**No program prints, under Q1 and Q2, what perl does not print.**
Finding 1 is a change from today's behaviour, not a wrong answer: its
programs either agree with perl once the test is gone, or fault later.

| Finding | Kind | Directory | What the text must say |
|---|---|---|---|
| 1. Q2 proves a `returns` test whose way out is a match or a readline. That test also checks the count where a list is wanted (one value, not none, not two); and in a list the value's type follows the context (`/g` gives a Str from a "Bool") | differs from today; false claim (the preamble's "faults where it faulted, with the same words", and fact 2's "tests one value") | `f1-match/` | Never prove a way out that the type pass's list-shapes cover (a match, a readline, a ternary or `\|\|` with one in it); or prove only the type and keep the count test where a list is wanted. And say whether a count's failure under the knob is `internal:` or today's fault |
| 2. "Its last statement is a `return` or an expression": to perl, `say "hi"` is an expression; in the tree it is a `call` statement, which the type pass never reads as a way out, and the generator gives back true | wording read two ways | `f2-last-call/` | Name the kinds: a `return` with a value, or an expression statement (`do`) that is not `novalue`. A sub with any way out the type pass did not read is not proven |
| 3. The counted loop always binds `rt_int`, so a builder may prove every typed counted loop's binding | wording read two ways | `f3-loop/` | Proven only when `Int` is under the declared type |
| 4. "The parameter's test is most of what is left" is false of `grey-stream`: after Q1 it makes 35 tests that test (5 of a parameter) against 544,032 `returns` tests. And `ports.py` labels its Q1 column "Q3" | false claim, small | `OUTPUT.txt` | Limit the claim to `grey-flow` and `grey-xor`; fix the label |

## The programs

**Finding 1**, `f1-match/two.pl`:

    use v5.42;
    sub split_ab($s) returns Bool { return $s =~ /(a)(b)/ }
    my @r = split_ab("ab");
    say scalar(@r), ": @r";

- perl, on the erasure: `2: a b`
- today, with and without the knob: `fault: type: split_ab returns Bool, one value, and gave back 2 at two.pl line 2.`, exit 1
- the prototype: `2: a b`, exit 0; with the knob, today's fault

The commonest shape of it is the predicate, `predicate.pl`: `sub
has_x($s) returns Bool { return $s =~ /x/ }` with `map { has_x($_) }
("x", "y", "x")`. Today that faults `gave back nothing`; the prototype
prints `2`, as perl does.
- `moved.pl`: the fault moves. Today it is at the sub; with Q2 it is
  `fault: an odd number of values for a hash` on the next line, where
  perl warns and prints `1,k`.
- `global.pl` (`/g`, perl `a a a`) and `stdin.pl` (`<STDIN>` as
  `Maybe[Str]`, perl `2`) behave the same way.

**Finding 2**, `f2-last-call/say-last.pl`: `sub f() returns Int { say
"hi" } my $x = f(); say "got $x";`
- perl: `hi`, `got 1`
- today: `hi`, then `fault: type: f returns Int, and gave back a Bool`
- the prototype read strictly: today's fault
- the prototype read loosely (`R26_LOOSE=1`): `hi`, `got 1`

**Finding 3**, `f3-loop/bool.pl`: `for my Bool $i (1 .. 2) { say $i; }`.
perl prints `1` and `2`. Today it faults `$i is Bool, and was given an
Int`; with every counted loop's binding proven, it would print `1` and
`2`.

## Checked, and true

- `ports.py --count` gave every count in the text exactly: `grey-flow`'s
  1,625,381, 973,359 and 155,774, and about 576,000 operations;
  `grey-xor`'s and `grey-stream`'s likewise; and the shares, 23%, 38%,
  59%, 60% and 55%.
- The type review's 694 proven call sites of 1,052 match its
  `proven-tests.txt`.
- The timings moved by tens of percent between runs: typed from 0.78x to
  1.38x of untyped. The text's own table does not show Q1 gaining more
  than that noise.

## Tried, and found nothing

- Q1 changes nothing a program does: a proven test already returns at
  once without the knob.
- Q2 proves 175 of the 285 `returns` sites in the type review's five
  ports. All five print their expected output, with and without the
  knob.
- Nothing can write a counted loop's variable: `\$i`, `s///`, `chop` and
  a closure's assignment are all refused. A loop over `1.5 .. 2` binds
  Ints.
- 60 builtins and operators as a way out: wherever Q2 proved one, the
  value held its type. `hex`, `~0` and `1 << 63` fault in the runtime
  first, and overflow faults (D36).
- A `return` inside `map`, `grep` or `sort` is refused. `return 1 if $c`
  is an `if`, so it stays tested. An anonymous sub does not inherit its
  outer sub's `returns`.
- A stamped container is held at every store, whatever is proven.
