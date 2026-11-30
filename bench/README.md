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
  the micro programs, the macro ones and all.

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

## Adding one

A program here is a Curly program that perl runs as it is (D2), and
bends to the language (D8). It takes its size as its first argument and
begins:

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
