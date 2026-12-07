# The adversarial review of step 22e's proposal (2026-12-07)

A reader who did not write the proposal (`PLAN.md`, "22e: the numeric
operators' Int branch in place") was given it, its evidence
(`briefs/step22e/`), perl 5.42 and the compiler. It was asked for a
program that, with 22e as described, prints what perl does not; or one
that faults, exits or prints otherwise than it does today; or a claim in
the text that is false.

Nothing of 22e is built, so the reader tested it the way the evidence
does. `measure.py`'s own `fast()`, imported unchanged, renames the
generated C's calls of the operators to `rtfast.h`'s inline twins.
`golden/` is `t/run.sh` with the driver swapped for one that applies it
and recompiles at `-O0 -Wall`. `both.sh` builds one program as it is today
and with 22e, under gcc and clang, and runs it as `t/run.sh` runs a test:
the knobs of `t/knobs.sh`, an empty environment, a stack of 8176 KB.
`stack/`, `claims/`, `transform/` and `equiv/` each have a `run.sh`; the
top-level `run.sh` reruns them all, and `OUTPUT.txt` is what that
printed, whole.

(This file was written by the session that asked for the review, from
the reader's report. The reader's harness would not let it write a report
file. The scripts, programs and `OUTPUT.txt` are the reader's own. The
session reran `stack/run.sh` and got the same outputs and frame sizes.)

**No program prints what perl does not, and every operator answers as it
does today.** One program stops otherwise than it does today: a fault
becomes a crash.

| Finding | Kind | Directory | What the text must say |
|---|---|---|---|
| 1. At `-O0` each inlined copy keeps stack slots of its own, so a C function's frame grows with the operations in it: under clang about 84 bytes an operation with 22e against 24 today; under gcc about 8 against 0. D68's limit on recursion counts 16 bytes a slot and 1 KB a call, and holds only while a frame fits that. A sub of many operations that recurses to the limit faults today and dies by SIGSEGV with 22e | differs from today | `stack/` | Facts 3 and 4 leave out the stack. The text must say how D68's count still runs out first: the generator counting the inline copies in what it tells `rt_enter`, or `RT_CALL_BYTES` raised to a measured bound, or copies that keep no slots. And the build must hold it with a sub of many operations that recurses to the limit, under both compilers |
| 2. The same without 22e, under clang only: a sub of 52 statements that recurses to the limit dies by SIGSEGV where gcc faults; 45 still hold. 22e brings clang's threshold down to about 12 to 15 statements, and gcc's to between 200 and 250 | a bug in the runtime as built (D68) | `stack/` | D68's own mend; 22e's answer to finding 1 should cover it, or say it does not |
| 3. "As measured: ... a `while`'s ... test (`rt_is_true`)". A `while`'s test, a C-style `for`'s, `unless`, `\|\|` and `or` are `rt_is_false`, which `measure.py`'s `FAST` does not rename, `rtfast.h` has no twin of, and `equiv.c` does not hold | false claim | `claims/` | Name `rt_is_false` apart, say it was not measured, and add it to `rtfast.h` and `equiv.c` if Q1 (a) takes it |
| 4. Q1 (a) takes `--` and `-=` (`rt_dec`, `rt_sub_from`), and the build makes `equiv.c` the runtime's own test; but `equiv.c` has no case of either, nor of Q1 (b)'s `rt_neg` and `rt_num_cmp` | wording read two ways | `claims/` | Every operator given an inline twin is first added to `equiv.c`, with a breakage of its own |
| 5. "About ten places" for a test's truth: ten lines of `codegen.ts`, and six rows of `names.ts` the text does not name (`&&`, `\|\|`, `and`, `or`, `&&=`, `\|\|=`) | wording read two ways | `claims/` | Name both |
| 6. `fast()` renames by text, so it rewrites inside a C string literal too. No benchmark or golden test has such a string, so no number moves | the evidence's tool would print wrong output on such a program | `transform/` | The build writes the names in the generator, never by a pass over the C |

## The program of finding 1

`stack/natural.pl`, 32 numeric operations in one sub:

    use v5.42;
    no warnings 'recursion';
    sub walk($n, $acc) {
        my $p = ($n * 31 + 7) % 1000003;
        my $q = ($p * $p - $n) % 65521;
        my $c = $p + $q * 2 - $n % 13;
        $acc = $acc + 1 if $c > 100 && $c < 1000000;
        my $d = ($c * 17 + $p) % 9973;
        my $e = ($d * $d + $q - $c) % 32749;
        $acc = $acc - 1 if $e > 1000 && $e < 30000 && $d != 5;
        return walk($n + 1, ($acc + $c) % 1000);
    }
    say walk(0, 0);

- today, under gcc and under clang, and with 22e under gcc: `fault:
  recursion too deep at ...natural.pl line 13.`, exit 1
- with 22e under clang: no message, exit 139 (SIGSEGV)

That program recurses for ever, so perl runs until memory is gone. The
session ran a version bounded at a depth of 20,000 (`return $n >= 20000
? $acc : walk(...)`): perl prints `24`. Today, under both compilers, it
is `fault: recursion too deep` (D68: the limit is the implementation's).
With 22e under clang it is SIGSEGV, exit 139.

With `stack/gen.py`'s subs (N statements of `$x = $x + k;` that recurse):
- 22e under clang dies from 15 statements; the frame goes from 0x3b0 to
  0x900 bytes.
- 22e under gcc dies at 250 statements; 200 still fault as they should.
- Today under clang, 52 statements die and 45 hold.

## Tried, and found nothing

- The golden suite through 22e, after making it fail on purpose (with
  `RTF_MOD_SIGN=0`, 2 of 20 `%` tests fail): 4,423 tests, none failed
  under gcc, none under clang. Under clang with UBSan and ASan, the 403
  tests that use `%`, `++`, `--`, `*`, `<=>` or an overflow pass too. No
  compile printed a `-Wall` warning.
- `equiv.c` rerun: 9,309 cases, none different under either compiler;
  166 and 197 with its two breakages, as the text says.
- `rt.c` read against fact 1, which holds. Only `rt_int` and `rt_bool`
  set those tags, a Bool's payload is always 1 or 0, and a fault prints
  the runtime's own words and line.
- No knob is moved by an Int operation: the collector's, the virtual
  clock, `CURLY_TYPE_CHECK_ALL`. No generated call of these operators
  has two arguments that can fault. `nm` shows that both compilers do
  inline the copies at `-O0`.
- `measure.py` rerun on `arith`, `calls` and `life` (gcc, 3 runs):
  0.37x, 0.39x and 0.66x, as the text says.
