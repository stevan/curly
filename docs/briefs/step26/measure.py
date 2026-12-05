#!/usr/bin/env python3
"""What step 26's proposal would gain (its evidence): the C the compiler
writes today for two typed programs, patched by hand the way the proposal
would have the generator write it, and each variant timed against the
untyped program and perl.

    python3 docs/briefs/step26/measure.py [REPS]

The programs are bench/arith.pl and bench/calls.pl, and this directory's
arith.pl and calls.pl, the same with their variables, parameters and
returns typed (perl, given the erasure, prints the same: this script
holds every variant's output to perl's). The variants:

  untyped     bench/NAME.pl as the compiler writes it
  typed       NAME.pl as the compiler writes it
  knob        typed, each proven test, and each returns test of an
              expression of the returned type, made under
              CURLY_TYPE_CHECK_ALL alone (the proposal's first part)
  inline-gN   knob, and each + - * %, < and > of two operands proven
              Int done by rt26.h's helpers, a comparison a C truth that
              the `if` or `?:` tests as it is; N the guard: 0 trusted, 1
              the tags looked at under the knob alone, 2 always
  anyi-g2     arith only: inline-g2 with the counted loop's $i an Any,
              so that `$x * 48271 + $i`'s add stays the runtime's

And the guard made to fail on purpose: arith's `$x` started as the Num
1.5, which the checker would have proved an Int; inline-g2 must stop with
`internal:`, where inline-g0 reads the double's bits as an integer.

Each patch is asserted to match exactly once: when the generator's output
moves, this script stops, and says which. Nothing in the tree is written:
the copies are under build/m26/. CPU time, the least of REPS runs (9) taken
by turns, at the benchmark's largest size; a shared machine moves it by
tens of percent, so compare within one run."""
import os
import re
import resource
import shutil
import subprocess
import sys

HERE = 'docs/briefs/step26'
WORK = 'build/m26'
PERL = os.environ.get('CURLY_PERL', 'perl')
CC = os.environ.get('CURLY_CC', 'cc')


def sub(text, old, new, count=1):
    n = text.count(old)
    assert n == count, f'the generated C has moved: {n} of {old[:70]!r}'
    return text.replace(old, new)


def knob(text, proven):
    text = sub(text, '#include "rt.h"\n', '#include "rt26.h"\n')
    text, n = re.subn(r'\n( *)(rt_type_test\([^;]*, 1\);)', r'\n\1if (__builtin_expect(cx->type_all, 0)) \2', text)
    assert n == proven, f'the generated C has moved: {n} proven tests'
    return text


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


def compile_pl(src, out):
    env = {**os.environ, 'CURLY_RT_OBJ': os.path.abspath(f'{WORK}/rt.o')}
    r = subprocess.run(['node', 'bin/curlyc.ts', '-o', out, src], env=env, capture_output=True, text=True)
    assert r.returncode == 0, (src, r.stderr[:300])
    return open(f'{out}.c').read()


def cc(c_text, out, guard):
    open(f'{out}.c', 'w').write(c_text)
    r = subprocess.run([CC, '-O0', '-w', f'-DRT26_GUARD={guard}', f'-I{HERE}', '-Iruntime', '-o', out, f'{out}.c', f'{WORK}/rt.o', '-lm'],
                       capture_output=True, text=True)
    assert r.returncode == 0, (out, r.stderr[:500])


def variants(name, typed_c):
    edits = ARITH if name == 'arith' else CALLS
    proven = 4 if name == 'arith' else 2
    k = knob(typed_c, proven)
    if name == 'calls':
        k = sub(k, *RETURNS, count=2)
    inline = k
    for old, new in edits:
        inline = sub(inline, old, new)
    out = {'knob': (k, 1)}
    for g in (0, 1, 2):
        out[f'inline-g{g}'] = (inline, g)
    if name == 'arith':
        out['anyi-g2'] = (sub(inline, 'f[7] = rt_int_add(cx, f[6], f[5]);', 'f[7] = rt_add(cx, f[6], f[5]);'), 2)
    return out


def once(cmd):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    r = subprocess.run(cmd, capture_output=True, env={'PATH': os.environ.get('PATH', '')})
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    assert r.returncode == 0, (cmd, r.stderr[:300])
    return (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime), r.stdout


def broken(typed_c):
    """The guard, made to fail: `$x` starts as a Num the checker took for
    an Int. Guarded always, it must stop with `internal:`."""
    c = sub(variants('arith', typed_c)['inline-g2'][0], 'f[3] = rt_int(INT64_C(1));', 'f[3] = rt_num(1.5);')
    for g, want in ((2, b'internal: type: the compiler proved an Int'), (0, None)):
        cc(c, f'{WORK}/broken-g{g}', g)
        r = subprocess.run([f'{WORK}/broken-g{g}', '10'], capture_output=True)
        if want is not None:
            assert want in r.stderr, f'the guard did not stop a Num: {r.stderr!r}'
        print(f'broken, guard {g}: exit {r.returncode}, {r.stderr.decode().strip()[:90]}')


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    for name in ('arith', 'calls'):
        n = size(name)
        runs = {'untyped': [f'{WORK}/{name}-untyped', n], 'typed': [f'{WORK}/{name}-typed', n]}
        compile_pl(f'bench/{name}.pl', runs['untyped'][0])
        typed_c = compile_pl(f'{HERE}/{name}.pl', runs['typed'][0])
        for v, (text, g) in variants(name, typed_c).items():
            cc(text, f'{WORK}/{name}-{v}', g)
            runs[v] = [f'{WORK}/{name}-{v}', n]
        runs['perl'] = [PERL, f'bench/{name}.pl', n]
        best, outs = {}, set()
        for _ in range(reps):
            for v, cmd in runs.items():
                t, out = once(cmd)
                outs.add(out)
                best[v] = min(best.get(v, float('inf')), t)
        assert len(outs) == 1, f'{name}: the variants print differently: {outs}'
        print(f'{name} at {n} ({reps} runs each, the least)')
        for v in runs:
            print(f'  {v:10} {best[v]:7.3f}s  {best[v] / best["untyped"]:5.2f}x untyped  {best[v] / best["perl"]:5.2f}x perl', flush=True)
        if name == 'arith':
            broken(typed_c)


if __name__ == '__main__':
    main()
