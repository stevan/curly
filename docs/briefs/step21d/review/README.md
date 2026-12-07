# Step 21d's proposal, reviewed

2026-12-05, by a reader who did not write the proposal ("21d, the
proposal: a handle a cycle holds", `docs/PLAN.md`). Asked to find a
program that compiles, runs without a fault and prints what perl 5.42
does not, with the mend in. Every line of perl's below is pasted from
`/opt/perl-5.42/bin/perl` run on this day; the prototype is
`build/proto21d/` as it was given, not modified.

**The short of it.** The counting is right for the graph it is given,
and the runtime's edges matched perl's references in every shape tried
(closures, objects, roles, scalar references, `map`/`sort`/`grep`,
exceptions unwinding). But the mend is **not exact**, for two reasons
the proposal's argument leaves out:

1. **The graph it counts is not the graph perl has.** An earlier
   collection has already swept the cycles that held no handle *then*.
   perl still has them, and whatever they point at is held for good.
   A handle dropped later, which such a cycle holds, is counted as
   freed and closed: WRONG, and which answer the program gives depends
   on when a collection ran. (Finding A: this one is the mend's own.)
2. **"Held" is not only cycles.** perl keeps a value where the runtime
   has no root at all, with no cycle anywhere: a `my` in the test of
   an `if` (to the end of the block *around* the `if`), the temporaries
   of a test while the `if`'s or `for`'s body runs, and a `die`'s value
   for the whole of its `catch`. (Findings B, C, D: WRONG today and
   WRONG with the mend; D276's and D402's sentence is false of these
   as it is of a cycle, and one of them is the commonest way a Perl
   programmer opens a file.)

## How to run

`run.sh PROBE.pl ...` runs each under perl and under the prototype with
`CURLY_GC_STRESS=1` and `=0`, each in a fresh directory, and prints
perl's output, the two outputs, `exit N` and the file `f` as the
program left it. `SAME`: all agree. `HELD`: perl says `size 0` and the
prototype faults `-s` (agreement, by the proposal's rule). `WRONG`: no
fault and a different answer. `LOUD`: a fault where perl answers (read
the line: several are a held handle seen through `open` or `-z`, or a
fault of another rule's, and are agreement or beside the point).
`CURLYC=/home/user/curly/bin/curlyc.ts` runs the build as it stands
instead. `make.py` writes `probes/*.pl` from `table.py` (the first
probe, `swept-cycle-held-live.pl`, is written by hand).

Every probe begins with the proposal's `mk`:

    use v5.42;
    use experimental "class";
    sub mk($n) {
        open(my $fh, ">", $n) or die "no $n\n";
        print $fh "hello";
        return $fh;
    }

## WRONG with the mend

### A. A cycle swept by an earlier collection still holds, to perl

`probes/swept-cycle-held-live.pl`:

    sub tie_to($leaf) {
        my $c = { leaf => $leaf };
        $c->{self} = $c;
        return 1;
    }
    my $leaf = { fh => mk("f") };
    tie_to($leaf);
    # Enough allocated for a collection to run with the knob off.
    for my $i (1 .. 4) { my $big = "x" x 1000000; }
    $leaf = undef;
    my $n = -s "f";
    say "size $n";

    perl:      size 0
    prototype: size 5     (stress=1)
    prototype: size 5     (stress=0)

Why: when the collection runs, `$c` is garbage and `$leaf` is live, so
no handle is "not reached", the count is not played (Q3's (a)), and
`$c` is swept. When `$leaf` is dropped the block that pointed at it is
gone; the count finds nothing pointing at the leaf and calls it freed.

Without the allocating line the cycle is still there at the one
collection `-s` asks for, and the prototype faults (HELD,
`swept-cycle-no-collection.pl`): **the same program is right or WRONG
by when a collection ran**, which no golden test under one knob shows.
Under `CURLY_GC_STRESS=1` it is always WRONG, with or without the
line.

Four more of the kind, all WRONG under both knobs:

| Probe | Shape | perl | prototype |
|---|---|---|---|
| `swept-cycle-handle-later` | the leaf is empty when the cycle is swept; the handle is put in after | `size 0` | `size 5` |
| `swept-cycle-closure` | `sub w($fh) { my $f; $f = sub () { my $k = $f; return $fh; }; }`, called with the caller's `$fh`, dropped later | `size 0` | `size 5` |
| `swept-cycle-returned` | `my $h = { fh => mk("f") }; $h->{self} = $h; return $h->{fh};` and the caller drops what it got | `size 0` | `size 5` |
| `swept-cycle-read` | the last, then `open` for reading and a line | `read nothing` | `read [hello]` |

`swept-cycle-returned` is the one a program will write: a thing in a
cycle hands out its handle.

What an exact mend needs: perl's leak must be remembered past the
sweep. One way: at **every** collection (so Q3's (b), which the
proposal says "buys nothing"), play the count over the garbage, and
set a bit that stays on every *reached* block that an unfreed block
points at ("perl will never free this"); a block with the bit is never
counted to none when it later becomes garbage, and when it is swept
its bit passes to the reached blocks it points at. The cost is then a
walk of the garbage at every collection, for every program. The other
way is to sweep nothing the count did not free, which is perl's leak
itself. Either is a larger step than the one proposed, and a different
answer to Q3.

### B. A `my` in the test of an `if` is perl's until the block around the `if` ends

No cycle. WRONG in the build as it stands too (run with `CURLYC=`),
and not mended by 21d. `probes/condmy-open-idiom.pl`, the whole
program:

    use v5.42;
    if (open(my $fh, ">", "f")) {
        print $fh "hello";
    }
    my $n = -s "f";
    say "size $n";

    perl:      size 0
    prototype: size 5     (stress=1 and stress=0)
    as built:  size 5     (stress=1 and stress=0)

Why: perl clears a `my` of a test when the scope *around* the
statement ends, not when the `if` does; the runtime's slot is dead
once the `if` is. `condmy-open-idiom-read` (`open` for reading after,
and a line): perl `read nothing`, the prototype `read [hello\n]`.
`condmy-open-idiom-in-sub` (the same inside a sub, measured before it
returns): perl `size 0`, the prototype `size 5`. Also WRONG:
`condmy-elsif`, `condmy-for-cstyle-kept` (`for (my $x = mk("f"); $go;
$go = 0) { }`, measured after), `scope-if-my-in-cond`. Agreeing: after
the sub returns (`condmy-open-idiom-after-sub`, `size 5` both), in a
bare block of its own (`condmy-in-bare-block`), a `while`'s
(`condmy-while`).

This is `if (open(my $fh, ...)) { ... }` with no `close`, then a look
at the file in the same block: not rare.

### C. A test's temporaries are perl's while the body runs

No cycle; WRONG as built too. `probes/cond-method-on-temp-read.pl`:

    class Writer {
        field $fh :param;
        method put($s) { print $fh $s; return 1; }
    }
    if (Writer->new(fh => mk("f"))->put(" there")) {
        open(my $in, "<", "f") or die "no\n";
        my $l = <$in>;
        say defined($l) ? "read [$l]" : "read nothing";
    }

    perl:      read nothing
    prototype: read [hello there]     (stress=1 and stress=0)

The smallest, `probes/stmt-if-cond.pl`:

    sub ig($x) { return 1; }
    if (ig(mk("f"))) {
        my $n = -s "f";
        say "size $n";
    }

    perl:      size 0
    prototype: size 5     (stress=1 and stress=0)

Why: perl frees a statement's temporaries at the next statement *of
the same scope*; the body of an `if` or a `for` is a scope inside, and
the test's temporaries wait for it to end. The runtime's slot for an
argument is dead once the call returns. WRONG the same way (perl
`size 0`, prototype `size 5`, both knobs): `cond-unless`, `cond-elsif`,
`cond-else`, `cond-postfix-if`, `cond-defined` (`if
(defined(mk("f")))`), `cond-ref-anon`, `cond-cstyle-for-test`,
`cond-range` (`for my $i (1 .. ig(mk("f")))`), `cond-nested-if`,
`cond-scalar-assign-in-cond`, `stmt-for-list` (`for my $i
(ig(mk("f")))`), `cond-method-on-temp`. Agreeing, because the runtime
happens to keep the value: within one expression (`&&`, `?:`, a
call's other arguments, `.`), a `map`'s or `grep`'s list, an argument
while its own call runs, a `for`'s list of things themselves. A
`while`'s test is not kept by perl either (`size 5` both).

### D. A `die`'s value is perl's for the whole of its `catch`

No cycle; WRONG as built too. `probes/catch-handle-itself.pl`:

    sub w() {
        try { die mk("f"); } catch ($e) {
            $e = undef;
            my $n = -s "f";
            say "size $n";
        }
        return 1;
    }
    w();

    perl:      size 0
    prototype: size 5     (stress=1 and stress=0)

Why: perl holds the value somewhere other than `$e` (`$@` is empty in
the block: asked) until the `catch` ends; the runtime's only root is
`$e`. Also WRONG: `catch-var-dropped` and `die-in-catch-measures` (a
hash holding the handle), `catch-called-sub` (`$e = 1`, the size taken
in a sub called from the block), `catch-after-inner-try`. After the
`catch` both say `size 5` (`scope-catch-var-after`, `catch-returns-early`,
`catch-loop-next`, `try-in-loop-second-pass`). Narrow: the program
must overwrite `$e` and look at the file inside the `catch`.

B, C and D say the same thing about the proposal's sentence: "the rule
is exact if a block points at another exactly where perl holds a
reference" needs "**and a frame's slot is live exactly as long as
perl's variable or temporary is**", and that second half is false in
three places today. The counting cannot mend them (the handle is
swept as plainly freed); they want the slots kept: a test's `my` to
the end of the block around it, a test's temporaries to the end of
the statement, a `die`'s value to the end of its `catch`. All three
make the runtime hold *longer*, which turns each WRONG into D402's or
D276's fault.

## Loud but unneeded faults

None found: no program where perl says `size 5` and the prototype
faults for a handle it thinks held. (`LOUD` lines of the run are a
held handle seen through `open` or `-z`, which is the rule working, or
another rule's fault: a reference as a hash key or in a string, an
unknown parameter of `new`, a `foreach` over a changed array.)

## Flaws in the C

Read: `perl_frees`, `files_reap` and `unreached` in the prototype's
`runtime/file.c`, against `mark`, `mark_container` and `rt_collect`.
Nothing found that a program shows. Notes:

- **`blessed` is an edge `mark` follows and the count does not.** It is
  the class's block of a `:repr` instance, and classes hang from
  `cx->core`, a root, so the block is always reached and takes no part.
  Sound as long as that holds; a line of comment should say so. I did
  not run a `:repr` program (it needs the referee).
- `holds_of` (a typed container's class) is followed by neither;
  the same argument. Not run with typed containers.
- The count, `256` a reference in `marked`, cannot overflow in 56 bits
  and cannot go below none: a block is pushed once, when its last
  counted edge goes, and only pushed blocks take from others. Two
  values of one block pointing at the same block are counted twice and
  taken twice. `PERL_FREED` (8) does not meet `REACHED`, `IS_ARRAY`,
  `IS_BUFFER` (1, 2, 4). The bit is left on swept blocks, which under
  the poison knob stay on the dead list: harmless, nothing reads it.
- The stack of marks is empty when `files_reap` runs (the mark loop
  ran it to none), so its reuse is safe; `freed_push` is
  `mark_container`'s growth copied.
- A held handle's record has `block == NULL`: `file_of` cannot find it
  (no handle's block is NULL), D276's and D402's tests walk the list by
  device and inode and do find it, and `files_release` shuts it. A
  handle closed by `close` inside a cycle has `f == NULL` and is freed
  as before (`closed-in-cycle`, `closed-in-cycle-reopen`: `size 5`,
  then written and read again, as perl).
- Under clang's UBSan and ASan (`-fno-sanitize-recover=all`), poison
  on and off, both stress settings: `san-mixed` (sixty handles, a third
  in hash cycles, a third in closure cycles, collections between, and
  one write handle held), `obj-two-objects`, `sref-self`, `closure-loop`,
  `scope-sort-cycles`, `swept-cycle-held-live`: no finding.

## Holes in the text

- **"Why this is exact"** argues from the blocks not reached *at this
  collection*. perl's count is over every block ever made and not
  freed; the difference is finding A. The sentence "A block that was
  reached takes no part: if anything live points at a thing, the thing
  is live" is true and beside the point: what matters is a reached
  block that garbage points at.
- **Q3**: (a) is recommended because "(b) buys nothing". (b), or
  something like it, is what A needs. This is the question to reopen.
- **"That is the whole risk, in two directions"**: there is a third,
  the roots (B, C, D), with no cycle in it. T990's class is wider than
  cycles, and D276's and D402's amendment ("true of what no cycle
  holds") would still be false.
- **Q6** ("build; the generator is the model either way"): the
  generator as described draws one graph and drops it; it cannot find
  A unless it also *forces a collection between making a cycle and
  dropping what the cycle points at*, and cannot find B to D unless it
  writes tests and `catch` blocks. The proposal's random run (609 runs,
  no difference) had neither. I would not build on (a) as written.
- **Q5** (the loud mend) is turned down for faulting "the program that
  writes a file in a sub and reads it after". With A, B, C and D open,
  the exact mend is no longer fifty lines; the loud one mends A (a
  write handle a collection closed is remembered) and not B to D
  either. Worth weighing again rather than taking as settled.
- **The tests**: "each also with the stress knob off" does not show A;
  a test of A needs both the allocation that forces a collection with
  the knob off, and its twin without (which must fault).
- **Q4 / D279**: with a line read from a handle a cycle holds, then
  `die "stop"`, perl names the handle and for one it freed does not
  (`seen-die-no-newline-held-read`, `-freed-read`):

      stop at seen-die-no-newline-held-read.pl line 19, <$fh> line 1.
      stop at seen-die-no-newline-freed-read.pl line 17.

  The prototype faults both ("a die or a warn with no newline at its
  end while a file a line was read from is open"), as today: loud. So
  Q4's (b) is as the proposal words it, and (a) is safe. But "freed"
  there must mean freed by perl's lights, so (b) inherits A to D: a
  handle of finding B is one perl still names.
- Observables the text does not name, all agreeing with the prototype:
  `unlink` of the held file and a new one made (`seen-unlink-reopen`:
  `size 2`, both), `rename` of it then `-s` of the new name
  (`seen-rename-size`: perl 0, the prototype faults, by device and
  inode), `-e`, `-f`, `readdir`, an `open` to append
  (`seen-append`: D276's fault; perl's file is `hello`, the append
  lost under it), `exit(3)`, an uncaught `die`, a fault (division by
  zero) with a handle held: the file is `hello` after each, as perl's.

## What held

187 probes in `probes/`, each under perl and the prototype with both
knobs: 30 WRONG (A 5, B 6, C 14, D 5), 17 refused by the language
(`state`, `$_` outside a loop, `\` before an element, `do`, a named
sub in a block, and mistakes of mine in a class), and the rest
agreeing: about 85 the same output and about 55 held by both (perl
`size 0` or its like, the prototype D402's or D276's fault).
`results.txt` is one whole run (175 of them: it was cut at its time
limit, and the twelve it lost were run in the batches before). By
class (agreeing unless listed above):

- Closures (16): made in a loop, each its own cycle; recursive through
  a `my`; capturing a parameter; a variable assigned after the closure
  was made, or by calling it; reassigned before the drop; an inner
  closure never made, whose variable the outer still captures (perl
  holds; so does the prototype); two closures of one scope, only one
  in the cycle (perl frees the other's handle; so does the prototype);
  a `my` of a cyclic closure's own body.
- Objects and roles (24 that compiled): a field that is the object,
  set by a method, an `ADJUST`, an inherited method, a role's method; an
  array or hash field holding `$self`; a closure in a field that
  mentions a field only (perl: **no** cycle, `size 5`, and the
  prototype agrees), `$self` (cycle), a method call (cycle), nothing;
  a closure a method returns, outliving the object (holds the one
  field it mentions and not the object, both); a field's default
  closure; two objects holding each other; one pointing at a cycle; a
  method called on a temporary; a reader's copy.
- Scalar references (4 that compiled; a reference to an element,
  `\my` and `\\` are refused): `$x = [\$x, $fh]`, a cycle that holds a
  `\$fh`, `$x = \$x` beside a handle it does not hold.
- Exceptions (12): a cycle as the `die`'s value; a cycle or a plain
  local unwound by a `die`, in a called sub and in the `try`'s own
  frame; rethrown; an argument of a sub that dies.
- `map`, `grep`, `sort`, `splice`, `pop`, slices, `delete`, `shift`,
  `$#l`, list assignment, a swap, nested data overwritten (22).
- Scopes left by `last`, `return`, the next pass of a loop, recursion
  twenty deep (9).
- What else a program sees of a held handle (11, above).

## Not tried

- `:repr` classes, typed containers (`my Int @a`, `ArrayRef[T]`),
  modules and imports: none run. The `blessed` and `holds_of` notes
  above are from reading.
- The random generator was not extended; everything here is by hand.
  Its natural additions are in "Holes", Q6.
- Directory handles and read handles beyond the proposal's own
  `many.pl`/`manydir.pl` and `san-mixed`; `ulimit` arithmetic (T994)
  was not rerun.
- `make test`, `make sanitize` over the suite with the prototype: not
  run (the prototype is a copy; only the probes named were run under
  the sanitizers).
- Whether perl's hidden holds end with B, C and D. They were found in
  an afternoon by asking where perl's scope is wider than the
  variable's; `sort`'s `$a`/`$b`, a sub's value in flight through
  several returns, `foreach` over a temporary list with `last`, and
  string repetition of lists were touched lightly or not at all.
- Only gcc for the plain runs, clang for the sanitizer runs.
