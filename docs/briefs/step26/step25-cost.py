#!/usr/bin/env python3
"""What step 25 costs a program with no annotation: every benchmark of
bench/ compiled by the tree as it was before step 25 (a81667e0, the last
commit before 25a; every change to bin/, compiler/src/ and runtime/ since
is step 25's) and by the tree as it is, the two binaries run by turns at
the benchmark's largest size, the least CPU time of REPS kept, and their
output held to each other.

    python3 docs/briefs/step26/step25-cost.py [REPS] [NAME...]

The old tree is checked out as a worktree under build/m26/, and removed
after. A shared machine moves a run by tens of percent: a program that is
faster after step 25 says how much. Peak memory is not measured here:
bench.py's launcher does that, and what moved is arithmetic, rt_array's
80 bytes made 96 by holds, holds_how and holds_of (D374)."""
import math
import os
import resource
import subprocess
import sys

BEFORE = 'a81667e0'
WORK = os.path.abspath('build/m26/cost')
TREE = f'{WORK}/before'


def size(name):
    for line in open(f'bench/{name}.pl'):
        if line.startswith('# sizes:'):
            return line.split()[-1]
    raise SystemExit(f'bench/{name}.pl names no sizes')


def once(path, arg, env):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    r = subprocess.run([path, arg], capture_output=True, env=env, cwd=WORK)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    assert r.returncode == 0, (path, r.stderr[:200])
    return (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime), r.stdout


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    names = sys.argv[2:] or sorted(f[:-3] for f in os.listdir('bench') if f.endswith('.pl'))
    os.makedirs(WORK, exist_ok=True)
    subprocess.run(['git', 'worktree', 'remove', '--force', TREE], capture_output=True)
    subprocess.run(['git', 'worktree', 'add', '-q', '--detach', TREE, BEFORE], check=True)
    # No knob: the binaries as a user runs them.
    env = {k: v for k, v in os.environ.items() if not k.startswith('CURLY_') or k == 'CURLY_PERL'}
    try:
        trees = {'before': TREE, 'after': os.getcwd()}
        for v, tree in trees.items():
            for n in names:
                r = subprocess.run(['node', f'{tree}/bin/curlyc.ts', '-o', f'{WORK}/{v}-{n}', os.path.abspath(f'bench/{n}.pl')],
                                   env={**env, 'CURLY_RT_OBJ': f'{WORK}/{v}-rt.o'}, capture_output=True, text=True, cwd=tree)
                assert r.returncode == 0, (v, n, r.stderr[:300])
        print(f'{"program":16}{"size":>9}{"before":>9}{"after":>9}{"change":>9}', flush=True)
        logs = []
        for n in names:
            best, outs = {}, set()
            for _ in range(reps):
                for v in trees:
                    t, out = once(f'{WORK}/{v}-{n}', size(n), env)
                    outs.add(out)
                    best[v] = min(best.get(v, float('inf')), t)
            assert len(outs) == 1, f'{n}: the two trees print differently'
            ratio = best['after'] / best['before']
            logs.append(math.log(ratio))
            print(f'{n:16}{size(n):>9}{best["before"]:9.3f}{best["after"]:9.3f}{100 * (ratio - 1):+8.1f}%', flush=True)
        print(f'geometric mean change: {100 * (math.exp(sum(logs) / len(logs)) - 1):+.1f}% over {len(logs)}')
    finally:
        subprocess.run(['git', 'worktree', 'remove', '--force', TREE], capture_output=True)


if __name__ == '__main__':
    main()
