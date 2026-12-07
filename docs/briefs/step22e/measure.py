#!/usr/bin/env python3
"""Step 22e's evidence: what the numeric operators' Int branch, done in
place with no type proof (rtfast.h), gains, and what it costs to compile.

    python3 docs/briefs/step22e/measure.py [REPS] [NAME...]

Part 1, every program of bench/ (or the NAMEs): the C the compiler writes
today, and the same C with each call of rtfast.h's operators made a call
of its inline twin (`fast`); both compiled at -O0 against one runtime,
run by turns at the largest size, the least CPU time of REPS (5) kept,
and their output held to each other. Also the C compiler's time over each
file, the least of three.

Part 2, the alternative it replaces (step 26's first text, Q1 to Q5):
briefs/step26/arith.pl and calls.pl, bench/'s two with their variables
typed, under five builds: the untyped program as it is and with `fast`;
the typed one as it is; the typed one with its proven tests behind
CURLY_TYPE_CHECK_ALL and its Int operators done by rt26.h's helpers, which
act on the checker's proof and test the tags always (`proven`); and the
typed one with the proven tests behind the knob and `fast`.

CURLY_CC names the C compiler (cc). Each patch of the generated C must
match exactly: when the generator's output moves, this stops and says so.
Nothing in the tree is written; the copies are under build/m22e/. A shared
machine moves a run by tens of percent: compare within one run."""
import math
import os
import re
import resource
import shutil
import subprocess
import sys
import time

HERE = 'docs/briefs/step22e'
TYPED = 'docs/briefs/step26'
WORK = 'build/m22e'
CC = os.environ.get('CURLY_CC', 'cc')
# The operators the measurements of the proposal's first text were taken
# with; rtfast.h also has twins of rt_sub_from, rt_dec, rt_neg,
# rt_num_cmp and rt_is_false, which equiv.c holds and these timings leave
# out. A rename by text: a C string with one of these names in it would be
# renamed too (the review's finding 6); no benchmark has one.
FAST = ['rt_add', 'rt_add_to', 'rt_sub', 'rt_mul', 'rt_mod', 'rt_inc', 'rt_num_lt', 'rt_num_gt', 'rt_num_le', 'rt_num_ge',
        'rt_num_eq', 'rt_num_ne', 'rt_is_true']


def sub(text, old, new, count=1):
    n = text.count(old)
    assert n == count, f'the generated C has moved: {n} of {old[:70]!r}'
    return text.replace(old, new)


def fast(text):
    text = sub(text, '#include "rt.h"\n', '#include "rtfast.h"\n')
    for name in FAST:
        text = re.sub(r'\b' + name + r'\(cx, ', name + '_f(cx, ', text)
    return text


def knob(text, proven, header):
    text = sub(text, '#include "rt.h"\n', f'#include "{header}"\n')
    text, n = re.subn(r'\n( *)(rt_type_test\([^;]*, 1\);)', r'\n\1if (__builtin_expect(cx->type_all, 0)) \2', text)
    assert n == proven, f'the generated C has moved: {n} proven tests'
    return text


# The typed programs' operators on proven Ints, for rt26.h's helpers.
ARITH = [
    ('f[6] = rt_mul(cx, f[3], rt_int(INT64_C(48271)));', 'f[6] = rt_int_mul(cx, f[3], rt_int(INT64_C(48271)));'),
    ('f[7] = rt_add(cx, f[6], f[5]);', 'f[7] = rt_int_add(cx, f[6], f[5]);'),
    ('f[8] = rt_mod(cx, f[7], rt_int(INT64_C(2147483647)));', 'f[8] = rt_int_mod(cx, f[7], rt_int(INT64_C(2147483647)));'),
    ('f[6] = rt_num_gt(cx, f[3], rt_int(INT64_C(1000)));\n                    if (rt_is_true(cx, f[6])) {',
     'int c6 = rt_int_gt(cx, f[3], rt_int(INT64_C(1000)));\n                    if (c6) {'),
    ('f[6] = rt_mod(cx, f[3], rt_int(INT64_C(7)));', 'f[6] = rt_int_mod(cx, f[3], rt_int(INT64_C(7)));'),
    ('f[2] = rt_add_to(cx, f[2], f[6]);', 'f[2] = rt_int_add(cx, f[2], f[6]);'),
]
CALLS = [
    ('f[1] = rt_num_lt(cx, f[0], rt_int(INT64_C(2)));\n        if (rt_is_true(cx, f[1])) {',
     'int c1 = rt_int_lt(cx, f[0], rt_int(INT64_C(2)));\n        if (c1) {'),
    ('f[2] = rt_sub(cx, f[0], rt_int(INT64_C(1)));', 'f[2] = rt_int_sub(cx, f[0], rt_int(INT64_C(1)));'),
    ('f[4] = rt_sub(cx, f[0], rt_int(INT64_C(2)));', 'f[4] = rt_int_sub(cx, f[0], rt_int(INT64_C(2)));'),
    ('f[6] = rt_add(cx, f[3], f[5]);', 'f[6] = rt_int_add(cx, f[3], f[5]);'),
    ('f[2] = rt_mul(cx, f[0], rt_int(INT64_C(31)));', 'f[2] = rt_int_mul(cx, f[0], rt_int(INT64_C(31)));'),
    ('f[3] = rt_add(cx, f[2], f[1]);', 'f[3] = rt_int_add(cx, f[2], f[1]);'),
    ('f[4] = rt_mod(cx, f[3], rt_int(INT64_C(1000003)));', 'f[4] = rt_int_mod(cx, f[3], rt_int(INT64_C(1000003)));'),
    ('f[7] = rt_add(cx, f[6], f[4]);', 'f[7] = rt_int_add(cx, f[6], f[4]);'),
]
RETURNS = ('    rt_type_returned(cx, want, r,', '    if (__builtin_expect(cx->type_all, 0)) rt_type_returned(cx, want, r,')


def size(name):
    for line in open(f'bench/{name}.pl'):
        if line.startswith('# sizes:'):
            return line.split()[-1]
    raise SystemExit(f'bench/{name}.pl names no sizes')


def generate(src, out):
    env = {**os.environ, 'CURLY_RT_OBJ': os.path.abspath(f'{WORK}/rt.o')}
    r = subprocess.run(['node', 'bin/curlyc.ts', '-o', out, src], env=env, capture_output=True, text=True)
    assert r.returncode == 0, (src, r.stderr[:300])
    return open(f'{out}.c').read()


def cc(text, out, flags=()):
    open(f'{out}.c', 'w').write(text)
    best = float('inf')
    for _ in range(3):
        began = time.perf_counter()
        r = subprocess.run([CC, '-O0', '-w', *flags, f'-I{HERE}', '-Iruntime', '-c', '-o', f'{out}.o', f'{out}.c'], capture_output=True, text=True)
        best = min(best, time.perf_counter() - began)
        assert r.returncode == 0, (out, r.stderr[:500])
    r = subprocess.run([CC, '-o', out, f'{out}.o', f'{WORK}/rt.o', '-lm'], capture_output=True, text=True)
    assert r.returncode == 0, (out, r.stderr[:500])
    return best


def once(cmd):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    # No knob: the binaries as a user runs them. bench/io.pl writes its file
    # where it runs.
    r = subprocess.run(cmd, capture_output=True, env={'PATH': os.environ.get('PATH', '')}, cwd=WORK)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    assert r.returncode == 0, (cmd, r.stderr[:300])
    return (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime), r.stdout


def race(runs, reps):
    best, outs = {}, set()
    for _ in range(reps):
        for v, cmd in runs.items():
            t, out = once(cmd)
            outs.add(out)
            best[v] = min(best.get(v, float('inf')), t)
    assert len(outs) == 1, f'the variants print differently: {[o[:80] for o in outs]}'
    return best


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    names = sys.argv[2:] or sorted(f[:-3] for f in os.listdir('bench') if f.endswith('.pl'))
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    WORK_ABS = os.path.abspath(WORK)

    print(f'Part 1: bench/, with and without the fast operators ({CC}, {reps} runs each, the least)')
    print(f'{"program":18}{"size":>9}{"as is":>9}{"fast":>8}{"compile":>10}{"fast":>8}', flush=True)
    logs = []
    for n in names:
        text = generate(f'bench/{n}.pl', f'{WORK}/{n}')
        t0 = cc(text, f'{WORK}/{n}-asis')
        t1 = cc(fast(text), f'{WORK}/{n}-fast')
        best = race({'asis': [f'{WORK_ABS}/{n}-asis', size(n)], 'fast': [f'{WORK_ABS}/{n}-fast', size(n)]}, reps)
        ratio = best['fast'] / best['asis']
        logs.append(math.log(ratio))
        print(f'{n:18}{size(n):>9}{best["asis"]:8.3f}s{ratio:7.2f}x{t0:9.2f}s{t1 / t0:7.2f}x', flush=True)
    print(f'geometric mean of fast over as is: {math.exp(sum(logs) / len(logs)):.2f}x over {len(logs)}')

    if sys.argv[2:]:
        return
    print(f'\nPart 2: the typed programs, against the helpers that act on the proof (rt26.h, tags tested always)')
    for n, edits, proven in (('arith', ARITH, 4), ('calls', CALLS, 2)):
        untyped = generate(f'bench/{n}.pl', f'{WORK}/{n}-u')
        typed = generate(f'{TYPED}/{n}.pl', f'{WORK}/{n}-t')
        proof = knob(typed, proven, 'rt26.h')
        for old, new in edits:
            proof = sub(proof, old, new)
        quiet = knob(typed, proven, 'rt.h')
        if n == 'calls':
            proof = sub(proof, *RETURNS, count=2)
            quiet = sub(quiet, *RETURNS, count=2)
        builds = {'untyped': (untyped, ()), 'untyped fast': (fast(untyped), ()), 'typed': (typed, ()),
                  'typed proven': (proof, ('-DRT26_GUARD=2',)), 'typed fast': (fast(quiet), ())}
        for v, (text, flags) in builds.items():
            cc(text, f'{WORK}/{n}-{v.replace(" ", "-")}', flags)
        best = race({v: [f'{WORK_ABS}/{n}-{v.replace(" ", "-")}', size(n)] for v in builds}, reps)
        base = best['untyped']
        print(f'{n} at {size(n)}: untyped {base:.3f}s; ' + ', '.join(f'{v} {best[v] / base:.2f}x' for v in builds if v != 'untyped'), flush=True)


if __name__ == '__main__':
    main()
