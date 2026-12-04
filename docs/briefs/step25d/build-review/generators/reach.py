# reach.py GEN N SEED MUTANT_ROOT: does a generator's draw reach a rule? The
# same N programs writes.py or classes.py would draw are compiled, to C or a
# refusal and no further (front.ts), by the build and by a copy of it with a
# rule broken; each the two disagree about is then run whole under the broken
# copy (harness.py). A rule the draw reaches shows INTERNAL here.
import json, os, random, subprocess, sys, tempfile
gen, n, seed, mut = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), os.path.abspath(sys.argv[4])
os.environ['CURLY_ROOT'] = mut
import harness, writes
rng = random.Random(seed)
if gen == 'classes':
    import classes
    harness.PERL = os.environ.get('CURLY_PERL_ROLES') or harness.PERL
    draw = lambda: classes.turned(writes.program(rng), rng)
else:
    draw = lambda: writes.program(rng)
seen, progs = set(), []
while len(progs) < n:
    p = draw()
    if p not in seen: seen.add(p); progs.append(p)
d = tempfile.mkdtemp(dir=os.environ.get('WORK'))
files = []
for k, p in enumerate(progs):
    files.append(os.path.join(d, f'{k}.pl')); open(files[-1], 'w').write(p)
real = os.path.abspath(os.path.join(harness.HERE, '../../../../..'))
def front(root, out):
    for i in range(0, len(files), 500):
        subprocess.run(['node', os.path.join(harness.HERE, 'front.ts'), root, out + str(i), *files[i:i + 500]], check=True)
    return dict(json.loads(l) for i in range(0, len(files), 500) for l in open(out + str(i)))
a, b = front(real, os.path.join(d, 'real')), front(mut, os.path.join(d, 'mut'))
moved = [k for k, f in enumerate(files) if a[f][0] != b[f][0]]
print(f'{n} programs; the two compilers disagree on whether {len(moved)} compile ({sum(1 for k in moved if b[files[k]][0] == "C")} only the broken one takes)')
harness.table([(f'{gen}|{k}', progs[k]) for k in moved[:150]], writes.ARGS)
