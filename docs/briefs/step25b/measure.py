#!/usr/bin/env python3
"""What it costs every program for a container to carry its elements' type
(step 25b's question, D372): the runtime patched in a copy, the benchmarks
that live on arrays and hashes built against each copy, and the CPU time
of each at its largest size, the least of several runs taken by turns.

    python3 docs/briefs/step25b/measure.py [REPS]

  base    the runtime as it is
  write   an array and a hash have one more word, `holds`, a mask of the
          tags an element may have, 0 for any; each store of an element,
          each value appended one at a time (`append`: a list being built,
          and a `push` of one value) and each hash value put looks at it.
          The copies of many values at once (`rt_list_add_all`, `unshift`,
          `splice`, a whole array or hash assigned) are not patched: this
          is the per-element paths, not all 37 places
  read    the same word, looked at on each element read instead
  both    both

No container in these programs has a type, so `holds` is always 0: this
is what a program with no annotation pays for the test being there.
Memory is not measured: it is arithmetic, a word (or two, with a class
for a stamp) on a block of 80 bytes for every array and hash.

The review of the proposal (briefs/step25b/review/, F9) found the first
version of this script had its append test in the wrong function and
tested a missing element on a read; and its own rerun gave +1.3%, +6.2%
and +5.1% where the proposer's gave -1.0%, -0.1% and -2.5%. What the
numbers bound is about 5% either way over all seven and 15% or more for
one program: nothing tighter.

Nothing in the tree is written: the copies are under build/m25b/."""
import os
import resource
import shutil
import subprocess
import sys

WORK = 'build/m25b'
FIELD = ('    struct rt_array *blessed;\n} rt_array;', '    struct rt_array *blessed;\n    uint64_t holds;\n} rt_array;')
TEST = 'if (__builtin_expect({a}->holds != 0, 0) && !(({a}->holds >> {v}.tag) & 1)) rt_fault(cx, "type");'
WRITE = [
    ('rt.c', '    if (at < 0 || (uint64_t)at >= a->count) rt_internal(cx, "an element that was made is not there");\n    a->items[at] = scalar(cx, v);',
             '    if (at < 0 || (uint64_t)at >= a->count) rt_internal(cx, "an element that was made is not there");\n    ' + TEST.format(a='a', v='v') + '\n    a->items[at] = scalar(cx, v);'),
    ('rt.c', '    reserve(cx, a, a->count + 1);\n    a->items[a->count++] = v;', '    reserve(cx, a, a->count + 1);\n    ' + TEST.format(a='a', v='v') + '\n    a->items[a->count++] = v;'),
    ('hash.c', '    rt_array *h = made(cx, hash, pair);\n    h->items[2 * pair + 1] = scalar(cx, v);', '    rt_array *h = made(cx, hash, pair);\n    ' + TEST.format(a='h', v='v') + '\n    h->items[2 * pair + 1] = scalar(cx, v);'),
]
READ = [
    ('rt.c', '    int64_t at = place(a->count, i);\n    return at < 0 ? rt_undef() : a->items[at];\n}',
             '    int64_t at = place(a->count, i);\n    if (at < 0) return rt_undef();\n    rt_value got_ = a->items[at];\n    ' + TEST.format(a='a', v='got_') + '\n    return got_;\n}'),
    ('hash.c', '    return pair < 0 ? rt_undef() : h->items[2 * pair + 1];\n}', '    if (pair < 0) return rt_undef();\n    rt_value got_ = h->items[2 * pair + 1];\n    ' + TEST.format(a='h', v='got_') + '\n    return got_;\n}'),
]
VARIANTS = {'base': [], 'write': WRITE, 'read': READ, 'both': WRITE + READ}
BENCH = {'array': None, 'hash': None, 'queue': None, 'life': None, 'trees': None, 'objects': None, 'grey-stream': None}


def sizes(name):
    for line in open(f'bench/{name}.pl'):
        if line.startswith('# sizes:'):
            return line.split()[2:]
    raise SystemExit(f'bench/{name}.pl names no sizes')


def build(variant, patches):
    tree = f'{WORK}/{variant}'
    shutil.rmtree(tree, ignore_errors=True)
    for part in ('bin', 'compiler/src', 'runtime'):
        shutil.copytree(part, f'{tree}/{part}')
    if patches:
        h = open(f'{tree}/runtime/rt.h').read()
        assert h.count(FIELD[0]) == 1
        open(f'{tree}/runtime/rt.h', 'w').write(h.replace(*FIELD))
    if patches:
        c = open(f'{tree}/runtime/rt.c').read()
        assert c.count('a->blessed = NULL;') == 2
        open(f'{tree}/runtime/rt.c', 'w').write(c.replace('a->blessed = NULL;', 'a->blessed = NULL; a->holds = 0;'))
    for name, old, new in patches:
        text = open(f'{tree}/runtime/{name}').read()
        assert text.count(old) == 1, (variant, name, old[:60], text.count(old))
        open(f'{tree}/runtime/{name}', 'w').write(text.replace(old, new))
    env = {**os.environ, 'CURLY_RT_OBJ': os.path.abspath(f'{tree}/rt.o')}
    for b in BENCH:
        r = subprocess.run(['node', f'{tree}/bin/curlyc.ts', '-o', f'{tree}/{b}', f'bench/{b}.pl'], env=env, capture_output=True, text=True)
        assert r.returncode == 0, (variant, b, r.stderr[:300])


def once(variant, b):
    size = BENCH[b] or sizes(b)[-1]
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    r = subprocess.run([f'{WORK}/{variant}/{b}', size], capture_output=True)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    assert r.returncode == 0, (variant, b, r.stderr[:200])
    return (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime), r.stdout


reps = int(sys.argv[1]) if len(sys.argv) > 1 else 9
os.makedirs(WORK, exist_ok=True)
for v, p in VARIANTS.items():
    build(v, p)
print(f'{"program":14}' + ''.join(f'{v:>10}' for v in VARIANTS) + '    write   read   both  (over base)')
totals = {v: 0.0 for v in VARIANTS}
for b in BENCH:
    # The variants by turns, so that what else the machine is doing falls
    # on each alike; the least of each is kept.
    row, outs = {v: None for v in VARIANTS}, set()
    for _ in range(reps):
        for v in VARIANTS:
            t, out = once(v, b)
            row[v] = t if row[v] is None else min(row[v], t)
            outs.add(out)
    for v in VARIANTS:
        totals[v] += row[v]
    assert len(outs) == 1, f'{b}: the variants print differently'
    print(f'{b:14}' + ''.join(f'{row[v]:10.3f}' for v in VARIANTS) + ''.join(f'{100 * (row[v] / row["base"] - 1):+7.1f}%' for v in ('write', 'read', 'both')), flush=True)
print(f'{"all":14}' + ''.join(f'{totals[v]:10.3f}' for v in VARIANTS) + ''.join(f'{100 * (totals[v] / totals["base"] - 1):+7.1f}%' for v in ('write', 'read', 'both')))
