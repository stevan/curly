# Could the compiler be written in Curly? One pass, ported

A thought experiment of Stevan's (2026-12-03): replace the TypeScript
compiler with one written in Curly, so that Curly compiles itself. This
directory is the first measurement: one pass of the compiler,
`compiler/src/trans.ts` (step 20a, 258 lines), ported to Curly and held to
the original. Nothing here is part of `make test`; it is a record, and
the numbers below are as they were measured, not to be reused.

## Why it is cheaper here than usual

Every Curly program is a Perl 5.42 program. So a compiler written in
Curly runs under perl as it is, with nothing to build, and that is the
bootstrap's stage 0:

```
stage 0   perl 5.42 runs the compiler's source
              | compiles it
stage 1   the compiler, native
              | compiles it again
stage 2   its C must equal stage 1's, byte for byte
```

and for any program the C that `perl curlyc.pl` writes must equal what
`./curlyc` writes: D2 applied to the compiler itself. For stage 0 to be
stock perl, the compiler must keep to what stock perl runs: no roles
(D181), no `:repr` (D338), no `:export` (D350).

## What is here

- `trans.pl`: `compileTrans` ported, and a loop that reads cases from
  stdin and prints each one's table or refusal (message and line:column).
- `trans-classes.pl`: the same with its records as classes (`Pos`,
  `Atom`, `Seg`, `Piece`) in place of hashes, and `$x->{lo}` as `$x->lo`.
- `dump.ts`: the same cases through the real `compileTrans`, printed the
  same way.
- `cases.ts`: every `tr` and `y` the lexer finds in `t/`, `examples/`
  and the census's probes, and N generated: with everything allowed
  (bad escapes, ranges downward, flags twice, characters past U+00FF),
  or with `CLEAN=1` only what the language takes.
- `run.sh`: all of it, diffed and timed. `sh docs/briefs/selfhost/run.sh
  [N]` from the root; exits 1 if any two outputs differ.

## What it found

**The port agrees.** 69,366 distinct cases (677 from the tree, the rest
generated: 21,330 tables and 48,036 refusals), identical through the
TypeScript, through `trans.pl` under perl 5.42, and through `trans.pl`
compiled by `curlyc`. Made to fail first: with the final sort of
`first_wins` dropped, 665 of 1,958 cases differ (417 of 1,658 through
`run.sh 500`); with the U+0100 limit moved, 3.

**The language hardly got in the way.** 258 lines became 341, and one
construct was refused: `map { { lo => ... } } @list`, a hash first in a
`map` block, which perl may read either way; a `for` loop took its place.
The rest went over line for line:

- the helper `braced`, a closure, became an anonymous sub that assigns
  to a `my` it closes over (`$i += 1`);
- `refuse()`'s throw became `die "LINE:COL:MESSAGE\n"`, taken apart with
  `split /:/, $e, 3` in a `catch`;
- a `Set` became a hash and `exists`, `.every()` a loop, `{ ...q, hi }` an
  explicit hash, `Math.max` a `?:` (no `List::Util`, D347), `parseInt`
  `hex` and `oct`, `padStart` `"0" x $n`, `codePointAt` `ord`;
- the four `TR` constants became `my` variables of the file (no `use
  constant`).

**Speed is the gap, not the language.** 40,000 clean cases, the best of
seven runs each, on the cloud machine:

| | ms |
|---|---|
| the TypeScript under Node | 309 |
| `trans.pl` under perl | 851 |
| `trans.pl` compiled by `curlyc` | 895 |
| the same, with jemalloc preloaded | 789 |

The C of the program compiled at `-O2` in place of `-O0` changed
nothing: the time is the runtime's. Callgrind over 4,000 cases counts
about 285,000 instructions and 306 `malloc` calls for each `tr`, and by
instructions: `malloc` and `free` 44%, the checks of tags and numbers
14%, lists and loops 7.5%, hash lookups and stores 7.4%, the matcher and
`split` 5.5%, the collector 4.8%. But a faster `malloc` (jemalloc) took
only 12% of the time: the instructions in glibc's allocator are not
where most of the time goes.

## Would types help with the allocation?

Reasoned from the profile and the generated C, not measured: **directly,
very little.**

- **Numbers are not allocated now.** An Int or a Num sits in the 16-byte
  value itself, so there is nothing for a type to unbox; what types take
  away there is the check of the tag, and the call through the runtime
  for `+` (DESIGN.md: "Types are where speed will come from"). That is
  the 14% above, not the 44%.
- **Calls are not allocated now.** Arguments go by pointer on the C
  stack.
- **What is allocated is the program's own data**, and a type does not
  make it unneeded: a hash for each character's position, each atom,
  each range and each piece (about 22 a `tr`, three blocks each), a
  string for each character `split //` gives, the arrays of the lists,
  and the closure.
- **And each `foreach` over a container makes two arrays**, the copy its
  list is walked from (D77) and the containers it freezes (D80). It
  appears that a loop over one array, which is frozen for the loop, could
  walk the array itself: nothing may change it while it is frozen, so the
  copy shows nothing. That is a guess to check against D77's and D80's
  reasons, and it needs no types.

Where types would help is indirectly, **through records.** Here every
record is a hash: `$p->{lo}` is a dereference, a hash lookup by string
and checks of tags, where V8 has a fixed layout and a load at an offset.
A class, which the language has (17a, 17c), has fixed fields; with a
type on the variable, `my Piece $p`, the compiler could know the class
and make `$p->lo` a load from a known slot, and an object one block in
place of three. The rest of the allocation is the allocator's: D328 put
an allocator of the runtime's own off until types are in, its prototype
taking `make bench` from 1.08 of perl's time to 0.90.

## Records as classes

Asked next (Stevan, 2026-12-03): would classes, which have fixed fields,
do for the records what V8's fixed layouts do? `trans-classes.pl` is
`trans.pl` with its four kinds of record made classes and nothing else
changed. It agrees with the TypeScript over the same 69,366 cases,
under perl and compiled. (Its first version did not: `refuse` built its
message as `"$pos->line:..."`, which interpolates the object and leaves
`->line` as text. perl printed the object's address there in silence, in
703 cases; the compiled program stopped at the first with `a reference
where a string is wanted`. Never WRONG, on the experiment's own bug.)

| | instructions, 4,000 cases | `malloc` | ms, 40,000 cases |
|---|---|---|---|
| hashes (`trans.pl`) | 1,142 million | 1.22 million | 989 |
| classes (`trans-classes.pl`) | 1,206 million | 1.39 million | 1,050 |
| classes, each field out of its cell | 995 million | 0.98 million | 896 |

The instructions and `malloc` calls are callgrind's, which do not move
between runs; the times are the best of twelve, the three interleaved,
which on this machine move by a tenth between runs. Under perl the class
version is slower still (1,582 ms to 1,076), every reader a method call.

**As things are, classes cost more than hashes.** A scalar field is a
cell from construction (D178, T432), and a cell is an array of its own:
two more `malloc` calls for each field, so a `Piece` of four fields is
about ten blocks where its hash was three. The third row is what the
class version measures with its twelve field cells taken out of the
generated C by hand (a measurement, not a proposal: the readers read
`RT_FIELD` itself), and it is the first to beat the hashes: 13% fewer
instructions, 20% fewer `malloc`s, 9% less time. A field that no closure
captures and no `\` takes a reference to (the compiler can see both in
the class's own text) would not need a cell; that is a proposal of its
own, to be weighed against D178's reasons, and needs no types.

**What types would add on top**, measured in the third row: the readers
are 3.5% of its instructions, finding them by name 2.1%, and the
constructors 11.9% (the names of `new`'s arguments matched one by one as
the program runs, and the object made). With a type that says what class
`$p` is, `$p->lo` could be a load from a known slot, with no call; and a
literal `Piece->new(lo => ...)` could have its names matched as it
compiles, which needs no types either. That is at most about a sixth of
what is left. The rest is what it was: allocation (an object is still two
blocks), the checks of tags, the copies of loops' lists and the strings of
`split //`. Classes, the cells gone and types together might take the
port from about three times Node's time to about two and a half: a
guess from these numbers, not a measurement.

## What a whole port would meet

From measuring the whole compiler (12,521 lines of TypeScript): about 800
closures; 147 `Map`s and `Set`s, 45 of their lookups keyed by a node of
the tree, which `refaddr` (D324) can key; 42 regex literals, one with
lookaround; BigInt in 10 places, for the range of a literal; and one
`spawnSync` of `cc`, where Curly has no `system` (Later), so a shell
script or foreign functions (18b). The lexer and the parser are large
closures over state that changes, which may want to become subs passing
a record. And the speed above.

## Where to pick this up

Put off by Stevan (2026-12-03) until types (steps 25 and 26) are in.
Then, in this order, every number above taken again rather than reused:

1. **Rerun `run.sh` as it stands**, and the callgrind counts, to see what
   the types and anything else landed since have moved.
2. **Write the port's records with types**, `my Piece $p`, once the
   annotations exist, and measure what a known class does to `$p->lo`
   (a load from a known slot, where it is now a method found by name and
   called).
3. **The cell of a field** (D178, T432): a field that no closure in the
   class captures and no `\` takes a reference to needs none. Measured
   here by hand at 13% fewer instructions and 20% fewer `malloc`s than the
   hashes; a proposal of its own, which needs no types.
4. **A constructor's names matched as the program compiles**, for a
   literal `Class->new(name => ...)`: the constructors are 11.9% of the
   instructions once the cells are gone. Needs no types either.
5. **A `foreach` over one array**, which is frozen for the loop, walking
   the array itself instead of a copy (D77, D80): a guess that the copy
   shows nothing then, to check against those decisions' reasons.
6. **The runtime's own allocator** (D328), which waits for types too:
   jemalloc took 12% here, and D328's prototype took `make bench` from
   1.08 of perl's time to 0.90.
7. Then **the next pass to port**, pass by pass, each held to its
   TypeScript twin over every golden test before the next: `regex.ts`
   (609 lines) is the other pure one, then the lexer.
