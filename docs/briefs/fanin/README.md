# Why `grey-flow-fanin` grows faster than perl

**Deferred** (D328, Stevan, 2026-11-30): kept as data, and revisited once
classes, modules and types are in (`PLAN.md`, steps 25 and 26), when its
numbers are to be measured again.

Stevan asked (2026-11-30) why `bench/grey-flow-fanin.pl`, SIZE publishers
merged into one Flow, takes time that grows faster than its work, where
perl's grows with it. Measured on the cloud machine (Intel Xeon at
2.1 GHz, 4 cores; 48 KiB L1d and 2 MiB L2 a core, 260 MiB L3 shared;
glibc 2.39's malloc), user CPU seconds, one run each. A shared machine
moves single runs by tens of percent; the steps below are larger than that.

## What it is

**The collector walks the whole heap, and the heap stops fitting in the
cache.** Each collection marks what is live and then sweeps the list of
every block, live or dead (`rt_collect`); `malloc` places the blocks where
it likes, so the list's order is not the memory's. While the heap fits in
the 2 MiB L2 the walk is cheap; past it nearly every block visited is a
miss, and past what the TLB covers, worse. glibc's own `malloc` and `free`
of those blocks add the same kind of misses. perl counts references and
never walks its heap, so it has no such step.

The work itself is linear. Under callgrind the instructions grow exactly
with the width (1.22, 2.56 and 5.12 billion at 64, 128 and 256); the time
per instruction is what rises.

## The evidence

**Time by width** (curly as built; with jemalloc preloaded, the same
binary; perl):

| width | curly | jemalloc | perl |
|---|---|---|---|
| 32 | 0.11 | 0.08 | 0.16 |
| 64 | 0.21 | 0.14 | 0.30 |
| 128 | 0.53 | 0.31 | 0.60 |
| 256 | 1.40 | 0.61 | 1.31 |
| 512 | 3.05 | 1.72 | 2.77 |
| 1024 | 6.74 | 3.19 | 6.08 |
| 2048 | 31.3 | 7.78 | 12.8 |

Per doubling, curly takes about 2.5 times as long while the heap crosses
the L2 (64 to 256), about 2.2 after, and 4.6 from 1024 to 2048 (heap about
44 MB); perl about 2.1 throughout; jemalloc's about 2.2. A second run at
2048 took 21.8 and 23.6 seconds; the step is there each time. All of it
is user time: at 2048, 0.04 seconds of system time and 11,121 minor page
faults, so the kernel is not in it.

**Cache misses**, cachegrind with the last level set to the L2's size
(`--LL=2097152,16,64`): 37,772 last-level data misses at width 64, and
36,019,899 at 256, about 950 times as many for 4 times the work. By
function at 256: the sweep (`rt_collect`) 41%, `mark` 13%, glibc's
`_int_malloc` 22% and its `free` paths about 17%. Cachegrind's default
last level is the 260 MiB L3, which is why the first look found nothing.

**Where the time goes at 2048**, 40 stack samples taken with gdb from the
running program (built with `-g`, no valgrind): 24 in the collector (the
sweep 9, marking 6, the sweep's calls of `free` 8, `storage` 1), 12 in
glibc's `malloc` (for blocks 7, and `realloc` for arrays' storage 5), 4
in the program.

**What does not help**: collecting less often (D66's threshold at 2 and 4
times what is live, in a copy of the runtime): at 2048, 21.8 seconds
became 21.2 and 18.9, for 1.5 and 2.4 times the memory; the number of
collections is not the problem, each walk over a scattered heap is. The
perl-core report's T8 alone (freed blocks kept on lists by size class,
`../perl-core/alloc_patch.py`): no change on fan-in (2.89 and 2.79
seconds at 512), since the blocks still come from glibc, scattered.

## The prototype

`carve_patch.py`: T8, and every block of 256 bytes or less carved from
64 KB chunks of its own size class, as jemalloc's slabs are, never given
back. A copy of the runtime only. Fan-in: 0.29 seconds at 128 (0.64 as
built), 1.88 at 512 (2.73), 12.1 at 2048 (24.3), printing the same. Still
faster growth than perl's (`make bench`: size^1.49 against 0.98 at 32 to
128): the sweep still walks a list in no order of the memory's, and arrays'
storage still comes from `malloc`, `realloc` and `free`. Samples at 2048,
40: the collector 23 (the sweep 12, its `free` of arrays' storage 8,
marking 2, `storage` 1), taking a block off a free list 7 (the list's
next block is a miss of its own), `malloc` for arrays' storage 5, the
program 5.

The whole of `make bench` on the prototype (a worktree with the patched
runtime, every run agreeing with perl), curly/perl at the largest size,
each against its own run's perl:

| program | as built | carved | | program | as built | carved |
|---|---|---|---|---|---|---|
| append | 5.82x | 2.96x | | io | 2.99x | 2.26x |
| arith | 1.45x | 1.30x | | life | 1.78x | 1.47x |
| array | 2.11x | 1.94x | | nbody | 1.20x | 1.04x |
| bf | 0.98x | 1.12x | | objects | 0.43x | 0.32x |
| calls | 0.60x | 0.60x | | queue | 2.73x | 1.70x |
| closures | 0.35x | 0.31x | | regex | 2.52x | 1.93x |
| float | 1.39x | 1.51x | | trees | 1.12x | 0.74x |
| grey-flow-depth | 0.48x | 0.36x | | utf8 | 0.93x | 0.82x |
| grey-flow-fanin | 0.79x | 0.51x | | words | 1.35x | 0.93x |
| grey-flow | 0.50x | 0.44x | | grey-stream | 0.70x | 0.62x |
| grey-mlp | 1.26x | 1.45x | | grey-xor | 0.52x | 0.41x |
| hash | 0.55x | 0.54x | | | | |

The geometric mean over the 23 went from 1.08x to 0.90x; peak memory
moved by less than a megabyte but for `io` (3.6 to 4.2 MB). Slower: `bf`,
`float` and `grey-mlp`, by 8 to 15%, within what one run on this machine
moves, and not repeated. The run warned that `bf` and `grey-stream` grow
faster than perl, each where perl's own exponent was low (0.78, 0.87),
which is how noise has looked here before; not repeated either.

## What would fix it, and what it costs

Not built; a runtime change of the collector's (D63, D65, D66, D322), for
Stevan to decide.

1. **The prototype, made a design**: blocks of a size class in chunks of
   their own, freed blocks on the class's list, nothing given back to the
   system. What D65's cap counts (the chunks, or what is live in them),
   what the poison knob keeps, and that a block is handed out again only
   after a collection (D322, as T8 has it) are to be settled. Measured:
   0.90x over the suite; fan-in halved, still growing faster than perl.
2. **And the sweep by chunk, in the memory's order, with arrays' storage
   from the same chunks**: the walk becomes a pass over each chunk from
   its start, which the hardware prefetches, and glibc leaves the hot
   path. This is what jemalloc gives the same binary, and jemalloc's
   growth from 128 to 2048 is 25 times against perl's 21 and the built
   runtime's 59; that the runtime's own would do as well is a guess. A
   larger change: the list of blocks goes, and every place that walks it.
3. **Linking jemalloc or mimalloc**: rejected here as a dependency the
   Mac does not have and a second allocator to trust; it is the baseline
   that says what 2 would reach.
4. **A larger threshold** (D66): measured above, and not the problem.
