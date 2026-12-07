#!/usr/bin/env python3
"""What types cost real code, and what step 26's proposal gives back: the
six grey-* benchmarks of bench/ made again with the classes the type
review annotated (briefs/step26-evidence/), held to the untyped ones and
to perl, and timed.

    python3 docs/briefs/step26/ports.py [EVIDENCE_DIR] [REPS] [--count]

EVIDENCE_DIR is that review's directory, docs/briefs/step26-evidence/ by
default; its setup.sh rebuilds the annotated ports from
examples/ and its patches. grey-executor's classes are grey-flow's and
grey-vector's are grey-matrix's, line for line (asserted), so each
benchmark's class block is replaced by the annotated one, the scenario
left as it is.

Each typed benchmark must print what the untyped one prints, at its
smallest size, and what perl prints of its erasure (written to a file,
not a pipe: `curlyc --erase` into a pipe can lose what is past 64 KiB, the
review's Part F). Then, by turns at the largest size, the least CPU time
of REPS (7):

  untyped   bench/grey-NAME.pl as the compiler writes it
  typed     the annotated benchmark as the compiler writes it
  Q1        typed, each proven test behind CURLY_TYPE_CHECK_ALL; the
            returns tests as they are, since which are proven needs the
            proposal's rule built

--count also builds a copy of the runtime that counts, as the program
runs, the numeric operations (each by whether both operands were Ints or
Bools) and the type tests (proven, tested, and of a return; a tested one
by its place), and runs each typed benchmark at its middle size with it.
The copy keeps its counters in globals, which the runtime may not
(D28): it is an instrument, under build/, and nothing else.

CURLY_CC names the C compiler (cc). Nothing in the tree is written; the
copies are under build/m26/ports/."""
import importlib.util
import os
import re
import resource
import shutil
import subprocess
import sys

WORK = os.path.abspath('build/m26/ports')
PERL = os.environ.get('CURLY_PERL', 'perl')
CC = os.environ.get('CURLY_CC', 'cc')
ANNOTATED = {'examples/grey-flow.pl': 'executor/examples/grey-executor.pl',
             'examples/grey-matrix.pl': 'vector/examples/grey-vector.pl',
             'examples/grey-stream.pl': 'stream/examples/grey-stream.pl'}
EXAMPLE_OF = {'examples/grey-flow.pl': 'examples/grey-executor.pl', 'examples/grey-matrix.pl': 'examples/grey-vector.pl',
              'examples/grey-stream.pl': 'examples/grey-stream.pl'}

spec = importlib.util.spec_from_file_location('greybench', 'tools/grey-bench.py')
gb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gb)


def classes_at(path):
    lines = open(path, encoding='utf-8').read().splitlines()
    start = next(i for i, l in enumerate(lines) if not l.startswith('#'))
    ends = [i for i, l in enumerate(lines) if gb.TESTS.match(l)]
    assert len(ends) == 1, path
    return lines[start:ends[0]]


def sizes(name):
    for line in open(f'bench/grey-{name}.pl'):
        if line.startswith('# sizes:'):
            return line.split()[2:]
    raise SystemExit(f'bench/grey-{name}.pl names no sizes')


def typed_benchmarks(ports):
    made = {}
    for scenario in sorted(os.listdir('bench/grey')):
        header = [l for l in open(f'bench/grey/{scenario}') if l.startswith('# classes:')]
        if not header:
            continue
        source = header[0].split(':', 1)[1].strip()
        name = scenario[:-3]
        # The annotated example's classes are the benchmark's, as they were.
        assert gb.classes(EXAMPLE_OF[source]) == gb.classes(source), f'{EXAMPLE_OF[source]} is not {source}'
        bench = open(f'bench/grey-{name}.pl', encoding='utf-8').read().splitlines()
        old, new = gb.classes(source), classes_at(f'{ports}/{ANNOTATED[source]}')
        assert len(old) == len(new)
        at = [i for i in range(len(bench) - len(old) + 1) if bench[i:i + len(old)] == old]
        assert len(at) == 1, (name, len(at))
        out = bench[:at[0]] + new + bench[at[0] + len(old):]
        path = f'{WORK}/typed-{name}.pl'
        open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        made[name] = path
    return made


def generate(src, out):
    r = subprocess.run(['node', 'bin/curlyc.ts', '-o', out, src], env={**os.environ, 'CURLY_RT_OBJ': f'{WORK}/rt.o'},
                       capture_output=True, text=True)
    assert r.returncode == 0, (src, r.stderr[:300])
    return open(f'{out}.c').read()


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, env={'PATH': os.environ.get('PATH', '')})
    return r.returncode, r.stdout + r.stderr


def once(cmd):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    r = subprocess.run(cmd, capture_output=True, env={'PATH': os.environ.get('PATH', '')})
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    assert r.returncode == 0, (cmd, r.stderr[:200])
    return (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime), r.stdout


def quiet(text):
    text, n = re.subn(r'\n( *)(rt_type_test\([^;]*, 1\);)', r'\n\1if (__builtin_expect(cx->type_all, 0)) \2', text)
    assert n > 0, 'no proven test in the generated C'
    return text


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, old[:60])
        text = text.replace(old, new)
    open(path, 'w').write(text)


COUNTERS = r'''
#include <stdio.h>
#include <stdlib.h>
static unsigned long long ii_[7], other_[7], tt_proven, tt_open, tt_ret, tt_param, tt_field, tt_var, tt_else;
static const char *opn_[7] = {"+", "-", "*", "%", "neg", "++ --", "compare"};
static void counts_out(void) {
    unsigned long long a = 0, b = 0;
    for (int k = 0; k < 7; k++) { a += ii_[k]; b += other_[k]; }
    fprintf(stderr, "COUNT operations: %llu of two Ints or Bools, %llu other\n", a, b);
    fprintf(stderr, "COUNT type tests: %llu proven, %llu tested (a parameter %llu, a field %llu, a variable %llu, else %llu), %llu returns\n",
            tt_proven, tt_open, tt_param, tt_field, tt_var, tt_else, tt_ret);
}
static void counted_(int k, rt_value a, rt_value b) {
    static int set;
    if (!set) { set = 1; atexit(counts_out); }
    int ia = a.tag == RT_TAG_INT || a.tag == RT_TAG_BOOL, ib = b.tag == RT_TAG_INT || b.tag == RT_TAG_BOOL;
    if (ia && ib) ii_[k]++; else other_[k]++;
}
'''


def counting_runtime():
    copy = f'{WORK}/counting'
    shutil.copytree('runtime', copy)
    edit(f'{copy}/rt.c', [
        ('static uint64_t magnitude(int64_t x) {', COUNTERS + 'static uint64_t magnitude(int64_t x) {'),
        ('rt_value rt_add(rt_ctx *cx, rt_value a, rt_value b) {\n', 'rt_value rt_add(rt_ctx *cx, rt_value a, rt_value b) {\n    counted_(0, a, b);\n'),
        ('rt_value rt_sub(rt_ctx *cx, rt_value a, rt_value b) {\n', 'rt_value rt_sub(rt_ctx *cx, rt_value a, rt_value b) {\n    counted_(1, a, b);\n'),
        ('rt_value rt_mul(rt_ctx *cx, rt_value a, rt_value b) {\n', 'rt_value rt_mul(rt_ctx *cx, rt_value a, rt_value b) {\n    counted_(2, a, b);\n'),
        ('rt_value rt_mod(rt_ctx *cx, rt_value a, rt_value b) {\n', 'rt_value rt_mod(rt_ctx *cx, rt_value a, rt_value b) {\n    counted_(3, a, b);\n'),
        ('rt_value rt_neg(rt_ctx *cx, rt_value a) {\n', 'rt_value rt_neg(rt_ctx *cx, rt_value a) {\n    counted_(4, a, a);\n'),
        ('static rt_value step(rt_ctx *cx, rt_value a, int d) {\n', 'static rt_value step(rt_ctx *cx, rt_value a, int d) {\n    counted_(5, a, a);\n'),
        ('static int compare_numbers(rt_ctx *cx, rt_value a, rt_value b) {\n',
         'static int compare_numbers(rt_ctx *cx, rt_value a, rt_value b) {\n    counted_(6, a, b);\n'),
    ])
    edit(f'{copy}/type.c', [
        ('const char *what, int proven) {\n',
         'const char *what, int proven) {\n'
         '    if (proven) tt_proven++; else { tt_open++;\n'
         '        if (!strncmp(what, "the parameter", 13)) tt_param++; else if (!strncmp(what, "the field", 9)) tt_field++;\n'
         '        else if (what[0] == \'$\') tt_var++; else tt_else++; }\n'),
        ('void rt_type_returned(rt_ctx *cx, int want, rt_value r, uint32_t mask, rt_value cls, int how, const char *shown, const char *what) {\n',
         'void rt_type_returned(rt_ctx *cx, int want, rt_value r, uint32_t mask, rt_value cls, int how, const char *shown, const char *what) {\n    tt_ret++;\n'),
    ])
    r = subprocess.run([CC, '-O1', '-w', f'-I{copy}', '-c', '-o', f'{copy}/rt.o', f'{copy}/rt.c'], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:500]
    return copy


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    evidence = os.path.abspath(args.pop(0) if args and os.path.isdir(args[0]) else 'docs/briefs/step26-evidence')
    if not os.path.isfile(os.path.join(evidence, 'setup.sh')):
        raise SystemExit(f'{evidence} has no setup.sh: it is not the type review\'s directory\n\n' + __doc__)
    if args and not args[0].isdigit():
        raise SystemExit(f'{args[0]}: neither the review\'s directory nor a count of runs\n\n' + __doc__)
    reps = int(args[0]) if args else 7
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    ports = f'{WORK}/work'
    r = subprocess.run(['./setup.sh'], cwd=evidence, env={**os.environ, 'S26_WORK': ports}, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:500]
    typed = typed_benchmarks(ports)

    print(f'{"program":18}{"size":>8}{"untyped":>10}{"typed":>8}{"Q1":>8}   ({CC}, {reps} runs each, the least)')
    for name, path in typed.items():
        small, big = sizes(name)[0], sizes(name)[-1]
        builds = {}
        builds['untyped'] = generate(f'bench/grey-{name}.pl', f'{WORK}/untyped-{name}')
        builds['typed'] = generate(path, f'{WORK}/typed-{name}')
        text = quiet(builds['typed'])
        open(f'{WORK}/q1-{name}.c', 'w').write(text)
        r = subprocess.run([CC, '-O0', '-w', '-Iruntime', '-o', f'{WORK}/q1-{name}', f'{WORK}/q1-{name}.c', f'{WORK}/rt.o', '-lm'], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[:300]
        erased = f'{WORK}/erased-{name}.pl'
        with open(erased, 'w') as out:
            assert subprocess.run(['node', 'bin/curlyc.ts', '--erase', path], stdout=out).returncode == 0
        outs = {v: run([f'{WORK}/{v}-{name}', small]) for v in ('untyped', 'typed', 'q1')}
        outs['perl'] = run([PERL, erased, small])
        assert len(set(outs.values())) == 1, f'grey-{name}: {[(k, v[0], v[1][:60]) for k, v in outs.items()]}'
        best = {}
        for _ in range(reps):
            for v in ('untyped', 'typed', 'q1'):
                t, _ = once([f'{WORK}/{v}-{name}', big])
                best[v] = min(best.get(v, float('inf')), t)
        b = best['untyped']
        print(f'grey-{name:13}{big:>8}{b:9.3f}s{best["typed"] / b:7.2f}x{best["q1"] / b:7.2f}x', flush=True)

    if '--count' in sys.argv:
        copy = counting_runtime()
        for name in typed:
            mid = sizes(name)[1]
            r = subprocess.run([CC, '-O0', '-w', f'-I{copy}', '-o', f'{WORK}/count-{name}', f'{WORK}/typed-{name}.c', f'{copy}/rt.o', '-lm'],
                               capture_output=True, text=True)
            assert r.returncode == 0, r.stderr[:300]
            r = subprocess.run([f'{WORK}/count-{name}', mid], capture_output=True, text=True)
            print(f'grey-{name} at {mid}, typed:')
            for line in r.stderr.splitlines():
                if line.startswith('COUNT '):
                    print('  ' + line[6:])


if __name__ == '__main__':
    main()
