#!/usr/bin/env python3
"""Random graphs of hashes, arrays and closures with write handles in them,
built in a sub and dropped; then the size of one file. perl says 5 where it
closed the handle at the drop and 0 where it still holds it."""
import random, sys, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
PERL = '/opt/perl-5.42/bin/perl'
ROOT = '/home/user/curly'
HEAD = 'use v5.42;\nmy @KEEP;\nsub mk($n) {\n    open(my $fh, ">", $n) or die "no $n\\n";\n    print $fh "hello";\n    return $fh;\n}\n'

def graph(rng):
    n = rng.randint(2, 6)
    kinds = [rng.choice('hhaac') for _ in range(n)]
    nh = rng.randint(1, 2)
    L = ['sub build() {']
    for i, k in enumerate(kinds):
        L.append(f'    my $n{i}' + (' = { };' if k == 'h' else ' = [];' if k == 'a' else ';'))
    for j in range(nh):
        L.append(f'    my $h{j} = mk("f{j}");')
    names = [f'$n{i}' for i in range(n)] + [f'$h{j}' for j in range(nh)]
    for i, k in enumerate(kinds):
        if k == 'c':
            caps = rng.sample(names, rng.randint(0, min(3, len(names))))
            body = ' '.join(f'my $u{x} = {c};' for x, c in enumerate(caps))
            L.append(f'    $n{i} = sub () {{ {body} return 1; }};')
    made = []
    for _ in range(rng.randint(1, 2 * n + 2)):
        a = rng.randrange(n)
        if kinds[a] == 'c': continue
        b = rng.choice(names)
        if kinds[a] == 'h':
            key = f'k{len(made)}'
            L.append(f'    $n{a}->{{{key}}} = {b};')
            made.append((a, key))
        else:
            L.append(f'    push @{{$n{a}}}, {b};')
    for a, key in made:
        if rng.random() < 0.2: L.append(f'    delete $n{a}->{{{key}}};')
    for i in range(n):
        r = rng.random()
        if r < 0.15: L.append(f'    push @KEEP, $n{i};')
        elif r < 0.25: L.append(f'    $n{i} = undef;')
    L.append('    return 1;\n}\nbuild();')
    return '\n'.join(L) + '\n', nh

def one(args):
    seed, = args
    rng = random.Random(seed)
    body, nh = graph(rng)
    out = []
    for j in range(nh):
        src = HEAD + body + f'my $s = -s "f{j}";\nsay "size $s";\n'
        d = tempfile.mkdtemp(prefix=f's{seed}-{j}-', dir='.')
        path = os.path.abspath(os.path.join(d, 'p.pl'))
        open(path, 'w').write(src)
        os.mkdir(d + '/perl'); os.mkdir(d + '/curly')
        p = subprocess.run([PERL, path], cwd=d + '/perl', capture_output=True, text=True, timeout=60)
        c = subprocess.run(['node', 'bin/curlyc.ts', '-o', os.path.abspath(d + '/bin'), path], cwd=ROOT, capture_output=True, text=True, timeout=300)
        if c.returncode != 0:
            out.append((seed, j, 'REFUSED', c.stderr.strip().split('\n')[0][-120:])); continue
        r = subprocess.run([os.path.abspath(d + '/bin')], cwd=d + '/curly', capture_output=True, text=True, timeout=60,
                           env={'PATH': os.environ['PATH'], 'CURLY_GC_STRESS': os.environ.get('STRESS', '1'), 'CURLY_GC_POISON': '1'})
        pw = p.stdout.strip() + p.stderr.strip()
        cw = 'held' if 'open for writing' in r.stderr else (r.stdout.strip() + r.stderr.strip())
        want = {'size 5': 'size 5', 'size 0': 'held'}.get(pw, '?' + pw)
        out.append((seed, j, 'ok' if cw == want else 'DIFF', f'perl {pw!r} curly {cw!r}', pw))
    return out

if __name__ == '__main__':
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    counts = {}
    with ThreadPoolExecutor(4) as ex:
        for res in ex.map(one, [(s,) for s in range(lo, hi)]):
            for r in res:
                k = r[2] + (' ' + r[4] if len(r) > 4 else '')
                counts[k] = counts.get(k, 0) + 1
                if r[2] != 'ok': print(r[:4])
    print(counts)
