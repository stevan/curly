# Benchmarks

Curly against perl 5.42 (D325). `make bench` runs every program here
under perl and compiled by `curlyc`, at three sizes, and holds each
run's output to perl's before its time counts. About three minutes;
real time, so never part of `make test`.

```
make bench                         # all of them
make bench BENCH="calls hash"      # some
make bench BENCH_ARGS=--quick      # each once at its smallest size: still accepted, still agreeing
python3 tools/bench.py append --sizes 10000,20000,40000 --timeout 60
```

## Reading it

```
               size      perl     curly curly/perl  perl MB curly MB
arith       2000000    0.165s    0.241s      1.46x      5.3      2.3
arith       4000000    0.328s    0.486s      1.48x      5.3      2.1
arith       8000000    0.650s    0.982s      1.51x      5.3      2.3
           compiled in 0.22s; time grows as size^0.99 under perl, size^1.01 here
```

- **perl, curly**: CPU seconds (user and system), the best of three runs.
  A machine shared with others moves these by tens of percent: compare
  runs on one machine, close together.
- **curly/perl**: below 1 is faster than perl.
- **MB**: peak resident memory.
- **compiled in**: `curlyc`'s own time for the program (Node and the C
  compiler); the runtime is compiled once and not counted. Perl has no
  such cost, and the run times leave it out.
- **grows as size^k**: how each one's time grows with the size. Every
  program's work is linear in its size, or nearly, so perl's k is about
  1. **GROWS FASTER than perl** when curly's k is more than 0.25 above
  perl's: a cost that is a bug whatever the machine (T791 was found this
  way). Not trusted when perl's smallest run is under 0.05 seconds.
- **DIFFERS from perl**: the run printed something else or exited
  otherwise; its time is not counted, and `make bench` exits 1.
- **past 30s**: the run was stopped (`--timeout`), and the larger sizes
  are not run.
- At the end, the geometric mean of curly/perl at the largest size, for
  the micro programs, the macro ones, the ports and all.

Every number, with the machine, the compilers and the commit, is in
`build/bench/results.json`. Nothing here is committed: the numbers are
stale on arrival.

## The programs

The **micro** ones each measure one thing: `calls` (subs), `arith`
(integers), `float`, `append` (`.=`), `utf8` (`substr` and `index` over
UTF-8), `hash`, `array` (push, shift, sort), `regex`, `closures`,
`objects` (classes), `io` (a file written and read), `queue` (a queue
drained from full with `shift`, and one built with `unshift`). The **macro** ones
are small programs: `trees` (binary trees, the collector's test),
`nbody`, `life`, `words` (word frequencies) and `bf` (an interpreter's
dispatch loop).

The **port** ones are larger programs made of grey-static's classes as
`examples/` ports them, each running a scenario rather than a test:

- `grey-stream` and `grey-flow`: the same work, a made-up access log
  parsed with a match, filtered, keyed and totalled by method and route,
  pulled through Stream and pushed through Flow (a publisher, four
  operations, a subscriber, each with its executor). Their output is
  the same, so the two times compare the two designs as well as the two
  languages.
- `grey-flow-depth` and `grey-flow-fanin`: how Flow scales. The size is
  the number of operations chained (2000 values through them), or of
  publishers merged (200 values each); the work is linear in it, so the
  growth says what one more operation or publisher costs.
- `grey-xor` and `grey-mlp`: Matrix and Vector training a network, from
  stevan/p5-matrix-utils's examples. `grey-xor` is `xor_training.pl`
  (2, 4 and 2, by epochs), whose time is in the tensor classes' objects
  and methods; `grey-mlp` is `mnist_training.pl`'s network (64, 32 and
  10, by samples, three epochs) on made-up 8x8 digits, whose loops run
  over the tensors' arrays, so that its time is in arithmetic.

There are no modules (step 18), so each carries its classes. Each
`bench/grey-NAME.pl` is made by `tools/grey-bench.py` (`make grey-bench`)
from its scenario, `bench/grey/NAME.pl`, which names the example whose
classes it takes (`# classes:`) and any part of `bench/grey/` it shares
(`# with:`); `make test` fails when one is not what the script makes now,
so the classes are the examples' own and cannot drift. Edit the
scenario or the example, never the file made from them.

## Adding one

A program here is a Curly program that perl runs as it is (D2), and
bends to the language (D8). It takes its size as its first argument and
begins (a port's kind is `port`):

```perl
# bench: micro
# sizes: 100000 200000 400000
# What it measures, in a line or two.
use v5.42;

my $n = 0 + (shift(@ARGV) // 1000);
```

(`0 +`: a string is not a range's end, and `shift(@ARGV)` with its
brackets before `//`.) Its work is linear in the size, so that the
growth means something; its output is a checksum or a count, the same
under every hash seed; and its sizes are chosen so that perl's smallest
run takes at least a tenth of a second and its largest about one.
