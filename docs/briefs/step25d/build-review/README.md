# The adversarial review of step 25d's build (2026-12-04)

A reader who did not write the build, given D391 to D398, `LANGUAGE.md`'s "A test narrows a type", the review of the proposal (`../../step25d-review/FINDINGS.md`), `types.ts` (`scan`, `writtenBy`, `writesIn`, `foreign`, `narrowable`, `region`, `factsOf`, `leaves`, `lineLoop`, `walkBody`, `walkStmt`, and `typeOf`'s `var`, `binary`, `ternary`, `assign`), the generator's part of D396 and perl 5.42, asked for a narrowing that outlives a write or holds where its test did not, a guard that may stay, a variable narrowed that something else writes, an undef past `//=`, a line loop whose variable is seen undef, a program the step changed, or a claim the build does not keep. Every program was run with `CURLY_TYPE_CHECK_ALL=1` and `CURLY_GC_STRESS=1` (the ones by hand with `CURLY_GC_POISON=1` too, `run.sh`), and held to perl on its erasure.

(This file was written by the session that asked for the review, from the reader's report word for word: the reader's own harness would not let it write a report file. The programs, their outputs and the generators are the reader's own. What was done about each finding is in `PLAN.md`, "25d", "The review of the build".)

**No hole: no wrong output, no `internal:`, no crash of the compiler, and no program that compiled before the step is refused after it.** Two gaps, both in what the reader is told and neither in what a program does:

| Finding | Directory | Kind |
|---|---|---|
| 1. D394 lists `T or LEAVE;` and `T and LEAVE;` with `exit` among the leaves. `defined $m or exit 3;` and `!defined $m and exit;` do not parse: `'or' after a statement joins it to what follows, to perl, which binds 'or' more loosely than '=': write it as an if`. There is no `=` and no statement before the `or`; perl runs both. The refusal is the parser's and older than the step (`c1bbca7d` gives it for the program with no annotation), so two of D394's guard shapes cannot be written for `exit`. The same words meet `defined $m or $c or return -1;`. | `f1-or-exit/` | gap: a decision's claim not kept, and a refusal whose words are false |
| 2. After a test that narrows nothing, the refusal does not say why. `return 0 unless defined $next; return $next;` of a `field Maybe[Int] $next` (D392's own case) is refused as `what Node->get returns is Int, and this is a Maybe[Int]: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives Int`. The reader has just tested it; what mends it is `my Maybe[Int] $n = $next;`, which nothing says. The same for a captured variable tested inside a closure (D398.7). Only a variable a sub writes gets the hint (D398.6 chose this for a field). | `f2-no-reason/` | gap: a refusal that does not name its reason |

Mends, one line each:

- **1**: either take `exit` among what may follow `or`/`and` in the parser, as `return`, `die`, `next` and `last` are, or strike `exit` from those two shapes in D394 and give the refusal its own words.
- **2**: one branch where the hint is added in `judge`: when the refused `Maybe` is a field's, or a variable whose owner is not the function being read, say "a field (a variable of outside this sub) is not narrowed (D392, D398): take it into a my of this block and test that".

Commands, for each: `docs/briefs/step25d/build-review/run.sh FILE`. Outputs are pasted in `NAME.out` beside each program; a program the parser refuses is `NAME.pl.txt`, and its `.out` has perl's output on the program with its annotations taken out by hand.

Finding 1, `f1-or-exit/or-exit.pl.txt`:

    use v5.42;
    sub f(Maybe[Int] $m) returns Int {
        defined $m or exit 3;
        return $m;
    }
    say f(4);
    say f(undef);

    perl:      4            [exit 3]
    compiler:  or-exit.pl:3:16: 'or' after a statement joins it to what follows, to perl,
               which binds 'or' more loosely than '=': write it as an if     [refused, exit 1]

`exit-unless.pl` (`exit 3 unless defined $m;`) and `or-return.pl` (`defined $m or return -1;`, `!defined $m and die ...;`) compile and print what perl prints.

Finding 2, `f2-no-reason/field.pl`:

    class Node {
        field Maybe[Int] $next :param = undef;
        method get() returns Int {
            return 0 unless defined $next;
            return $next;
        }
    }

    perl:      4
    compiler:  field.pl:7:16: what Node->get returns is Int, and this is a Maybe[Int]: it may be
               undef; EXPR // DEFAULT, or EXPR // die ..., gives Int (D368)   [refused, exit 1]

`closure.pl` is the same of a file's `my` tested in a closure. `field-mended.pl` and `closure-own.pl` take it into a `my` and run. `written-by-a-sub.pl` shows the hint the third case already gets. `do-while.pl` is a guard followed by a `do { } while` that assigns the variable: refused as `$m is Maybe[Int], and this is a Maybe[Num]`, with nothing saying the narrowing ended at the loop.

## Notes, in `notes/`

- **The knob does not see a narrowed read in a list** (`knob-in-a-list`, `knob-where-one-value`). D397 says each narrowed read is tested where it stands; D398.8 already narrows that to "where one value is wanted". Shown on a copy of the build with a rule broken (`broken.py m4`): of 29 read positions tried, 17 are `internal:`, 6 are blamed on the program (`fault: type: the parameter $x of take is Int, and was given undef`; also a method's parameter, a field's `:param`, `return`, `for my Int`), and 5 print with no complaint (`plain($m)`, `[$m]`, `@ints = ($m)`, `push @ints, $m`, `my ($p, $q) = ($m, 1)`, a slurpy). The remaining one was a spelling of mine the parser refuses. Nothing printed there differs from perl. What it costs: a table of tests whose sensor is a call's argument would see a wrong narrowing as `fault:`, not `internal:`. My generators count for this: every `fault: type:` class was read, and none names `take`'s parameter.
- **`m3` is not a rule on its own**: taking out the last filter of `factsOf` (`keep`, a test with a write says nothing) changes whether 1 of 3,000 drawn programs compiles, and that one runs the same. The left-of-`&&` filter (D398.1) and the regions' own cover everything I could construct. Belt and braces; nothing to mend.
- `or-die-with-bars`: `defined $m || die "no value\n";` is refused as `this statement only has a value, and nothing is done with it: perl warns that it is useless`. perl 5.42 runs it without a warning. Older than the step (the compiler before says the same); noted because it is the third spelling of the commonest guard and D394 has only `or`.
- `truth-of-a-number`: `if ($m) { return $m; }` of a `Maybe[Int]` is refused. By D393; but the reason given there and in `LANGUAGE.md` ("`0` and `""` are defined and false") is a reason about the false branch, which narrows nothing for a reference either. In the true branch it is defined.
- **The tree moved under the review**: `types.ts` changed at `c7906a66` (`writesIn` reads a sub's body; a default's write of the sub's own parameter is the sub's). The broken copies were made again after it, and every count below is of a run on that source. `git diff c7906a66 -- compiler runtime bin` is empty at `5f65f902`.

## Tried, and held

Generators are in `generators/` (each file's head says what it does); the tables by hand are `spellings.sh`, `defaults.sh`, `line-loops.sh`, with their outputs in `held/`, beside twelve programs written by hand.

- **Writes, at random** (`writes.py`): a test (22 that say `$m` is defined, 13 that only look it, 19 with a write in them, nested `!`, `not`, `&&`, `||`, `and`, `or`, `defined($m = E)`) by a region (about 90 forms: `if`, `else`, `elsif` chains, `unless`, `while`, `until`, the four modifiers, `?:`, `&&`, `||`, `and`, `or`, every guard shape, `//=`, `do { } while`, `for (;;)`, nested and in loops) by a write (62 statements, 15 expressions: `=`, `OP=`, `++`, `undef`, list assignment, chained, in a condition, a call's arguments, a `map`, `grep` or `sort` block, `try` and `catch`, each loop's head, a closure) by where the read stands (before, after, same statement, deeper, loop coming round). Each compiled program is run 12 times (`$m` undef, 5, 0; `$k` undef, 7; `$c` 0, 1). 5,000 programs (seed 25): 4,113 refused, 727 the same as perl, 155 a fault, 5 where perl itself loops; 1,500 more (seed 31): 1,232, 204, 64. An earlier draft of the generator, 4,000: 3,544, 306, 148. **None `internal:`, none differing.**
- **The same with an object** (`classes.py`): `Maybe[Shape]` narrowed by `isa Square`, by `defined` or by truth, `Maybe[Named]` by `does Loud`; the write another class's object or undef. 3,000: 2,571 refused, 193 the same, 231 a fault, 5 loop. None internal.
- **The same with the variable declared elsewhere** (`places.py`): a sub's `my`, an inner block's, the file's, a method's, an anonymous sub's, an ADJUST's. 2,500: 2,024 refused, 364 the same, 110 a fault, 2 loop. None internal.
- **Guards, every one** (`guards.py`): 6 tests by 5 leaves by 25 shapes (D394's six and nineteen look-alikes: the leave under a modifier, in a nested block, loop, `try`, closure, an arm of a chain, the test loosened) by 4 continuations. 3,000: 336 the same and 2,664 refused, and 336 is exactly the real guards (4 tests × 5 leaves × 6 shapes × 3 continuations, less the 24 of finding 1). No look-alike compiles.
- **Who writes** (`subs.py`): 15 writers that are not the function's own statements (closure made before the test, closure in a closure, a `map` or `sort` block in a closure, a named sub declared after, a method, a class's sub, an ADJUST, a field's initialiser and its `//=` default, the default of a sub's, a closure's and a method's parameter) by 10 regions, called between test and read or not called. 440, all refused. A sub in a `use`d module writing the module's own `my` is refused the same (by hand).
- **Spellings of a write** (`spellings.sh`): 61. 58 refused (by the type pass, or earlier: a loop's variable and `$_` are read-only, `\$m` of a typed variable is D370's, `local`, `read`, `@{[ ]}` are not in the language); the 3 that are no write (`s///r`, `tr///r`, a copy's `s///`) keep the narrowing and run the same.
- **D395** (`defaults.sh`): 40 right sides that might pass for an `Int` and are undef, a Num or unsigned to perl (`length` of an undef, an element past the end, `pop`, `int(1e30)`, `abs` of the least integer, `~0`, `hex` of sixteen f's, `10 ** 2`, `7 / 7`). 24 refused, 6 fault, 10 run the same and are whole numbers. Nothing gets undef past `$v //= E;`.
- **D396** (`line-loops.sh`): 32 shapes of a typed `my` given a line, on input ending in `0` with no newline. 13 the same, 3 fault (the line is no `Int`, `Num`, `Bool`), 16 refused. By hand: empty input, closures made in the body and called after the loop (perl gives each round its own variable, and so does the build: `changed,two,0,last` both), `next`, `last`, labels, nested loops of one name, a file's handle.
- **`isa`, `does`, truth**: `isa` of a role is refused (T807); a write of another class ends it; `Maybe[CodeRef]`, `ArrayRef`, `HashRef`, `ArrayRef[Int]`, `HashRef[Str]` narrow by truth and the four scalar types do not; a `:repr(SCALAR)` object is true.
- **Loops and re-entry**: `redo`, `continue`, `state`, `our`, `defer`, `finally`, `END`, a label on a bare block are not in the language; `last` with no label in `do { } while` and `next` in a bare block are refused. Recursion gives each call its own variable.
- **Regressions**: all 4,281 of `t/*.pl`, `examples/*.pl`, `bench/*.pl` through the front of the compiler before (`c1bbca7d`) and after (`front.ts`). Of the 4,139 there before: 2,113 give byte-identical C, 2,023 the identical refusal, 3 different C (`t/9201`, `t/9502`, `t/9602`, all annotated, each still printing what perl prints). None moved between compiling and refused. Every program with no annotation is among the identical. 142 files are new.

## The generators made to fail on purpose

`broken.py` makes copies of `compiler/`, `bin/`, `runtime/` in scratch, each with one rule taken out; the tree was not edited. `reach.py` compiles a generator's draw under both and runs what they disagree on.

| Rule taken out | Caught by | INTERNAL |
|---|---|---|
| m1, a block's narrowing does not end at a write | `writes` 3,000 / `classes` 1,500 / `places` 400 | 92 / 26 / 14 |
| m1b, the writing statement reads narrowed | `writes` | 51 |
| m2, an expression region narrowed whatever it writes | `writes` / `classes` | 1 / 1 (and 20 / 21 faults at `take`'s parameter: the first note) |
| m4, `A \|\| B` true says what both say | `writes` / `classes` | 11 / 4 |
| m5, any one-armed `if` is a guard | `writes` / `classes` / `guards` | 12 / 3 / 200 |
| m6, `do { } while` narrowed by its test | `writes` | 8 |
| m7, a variable a sub writes is narrowed | `subs` | 154 (0 by `writes`: its closures are made inside the region, which `writesIn` now ends anyway) |
| m8, a write in an `elsif`'s test | `writes` | 2 |
| m9, the left of `&&` outlives a write on its right | `writes` | 18 |
| m10, a chain whose first arm leaves is a guard | `guards` | 80 (0 by `writes`) |
| m11, `//=` narrows whatever `E` is | `writes` | 5 |
| m3, a test with a write still speaks | nothing | 0: see the notes |

`python3 t/checks.py erasure`: 0 failed, run after the last file was written.
