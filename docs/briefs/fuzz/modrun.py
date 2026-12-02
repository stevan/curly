#!/usr/bin/env python3
"""The differential fuzzer for programs of several files (step 18a):
programs from modgen.py, compiled with their -I directories, run, and
held to perl 5.42 given the same.

    python3 docs/briefs/fuzz/modrun.py FIRST COUNT [--jobs N] [--out DIR]

For each seed the program's files are written to a directory of its own,
compiled there by the driver (so that a module's path is spelled as perl
spells it), run under the knobs of t/knobs.sh, and perl is run under two
hash seeds; the roles perl when a file declares a role. The verdict is
run.py's judge. A refusal and a fault are counted by their messages, and
apart for a program that was mutated and one that was not: a program as
modgen.py first writes it is meant to be taken, so a refusal of one is the
generator's mistake or the compiler's, and each kind is kept once. Every
WRONG, WARNS, CRASH and UNJUDGED is kept in DIR/finds/SEED/, its files as
they were, with `run.sh` and the two outputs; the totals go to
DIR/totals-FIRST.json.
"""
import collections
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 't'))
os.chdir(ROOT)
import modgen
import run as fuzz

DRIVER = os.path.join(ROOT, 'bin', 'curlyc.ts')
lock = threading.Lock()


def knobs():
    out = subprocess.run(['sh', '-c', '. ./t/knobs.sh; env'], capture_output=True, text=True, check=True).stdout
    return {k: v for k, v in (l.split('=', 1) for l in out.splitlines() if '=' in l) if k.startswith('CURLY_') and k not in ('CURLY_PERL', 'CURLY_PERL_ROLES', 'CURLY_CC', 'CURLY_RT_OBJ')}


def one(seed, out, env, rt, tally):
    files, incs, done, roles = modgen.generate(seed)
    d = fuzz.fresh(os.path.join(out, 'work', str(seed)))
    for p, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, p)) or d, exist_ok=True)
        open(os.path.join(d, p), 'w').write(text)
    flags = [x for i in incs for x in ('-I', i)]
    which = 'mutated' if done else 'plain'
    built = subprocess.run(['node', DRIVER, *flags, '-o', 'prog', 'main.pl'], cwd=d, capture_output=True, text=True, env={**os.environ, 'CURLY_RT_OBJ': rt})
    perl = fuzz.PERL_ROLES if roles else fuzz.PERL
    # The referee of imports (D350), for a program with an export in it.
    referee = ['-I' + os.path.join(ROOT, 't', 'oracle'), '-Mimporter'] if any(':export' in text for text in files.values()) else []
    said = [fuzz.run([perl, *referee, *flags, 'main.pl'], {**fuzz.BASE_ENV, **env, 'PERL_HASH_SEED': s}, fuzz.PERL_LIMIT, cwd=d) for s in fuzz.SEEDS]
    keep = None
    if built.returncode == 1:
        msg = built.stderr.strip().split('\n')[0]
        msg = fuzz.norm(msg.split(': ', 1)[1] if ': ' in msg else msg)
        with lock:
            tally[f'refused {which}'][msg] += 1
            first = tally[f'refused {which}'][msg] == 1
        verdict = 'REFUSED'
        # One of each kind of refusal of a program nothing was done to.
        if which == 'plain' and first:
            keep = 'refused-plain'
    elif built.returncode != 0 or built.stderr or built.stdout:
        verdict, keep = 'CRASH', 'CRASH'
    else:
        ours = fuzz.run([os.path.join(d, 'prog')], {**fuzz.BASE_ENV, **env}, fuzz.OURS_LIMIT, cwd=d)
        verdict, why = fuzz.judge(said, ours)
        if ours not in (None, 'runaway') and (ours[0] < 0 or ours[2].startswith(b'internal: ')):
            verdict = 'CRASH'
        if verdict == 'LOUD':
            with lock:
                tally[f'fault {which}'][fuzz.norm(why)] += 1
                if tally[f'fault {which}'][fuzz.norm(why)] == 1 and which == 'plain':
                    keep = 'fault-plain'
        elif verdict != 'SAME':
            keep = verdict
        if keep:
            open(os.path.join(d, 'ours.txt'), 'w').write(repr(ours) + '\n')
    with lock:
        tally['verdicts'][f'{verdict} {which}'] += 1
        for m in done:
            tally['mutations'][f'{m}: {verdict}'] += 1
    if keep:
        open(os.path.join(d, 'run.sh'), 'w').write(f'# seed {seed}; {keep}; mutations: {done}\ncd "$(dirname "$0")"\n{"$CURLY_PERL_ROLES" if roles else "$CURLY_PERL"} {" ".join(referee + flags)} main.pl\nnode {DRIVER} {" ".join(flags)} -o prog main.pl && ./prog\n')
        open(os.path.join(d, 'perl.txt'), 'w').write(repr(said[0]) + '\n')
        open(os.path.join(d, 'compile.txt'), 'w').write(built.stdout + built.stderr)
        for junk in ('prog', 'prog.c', 'prog.rt.o'):
            if os.path.exists(os.path.join(d, junk)) and junk != 'prog.c':
                os.remove(os.path.join(d, junk))
        dest = os.path.join(out, 'finds', f'{keep}-{seed}')
        shutil.rmtree(dest, ignore_errors=True)
        shutil.move(d, dest)
    else:
        shutil.rmtree(d, ignore_errors=True)
    return verdict


def main(argv):
    first, count = int(argv[0]), int(argv[1])
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 4
    out = argv[argv.index('--out') + 1] if '--out' in argv else 'build/modfuzz'
    out = os.path.abspath(out)
    os.makedirs(os.path.join(out, 'finds'), exist_ok=True)
    rt = os.path.abspath(os.path.join(out, f'rt-{os.getpid()}.o'))
    env = knobs()
    tally = collections.defaultdict(collections.Counter)
    start = time.time()
    try:
        with ThreadPoolExecutor(jobs) as pool:
            for n, _ in enumerate(pool.map(lambda s: one(s, out, env, rt, tally), range(first, first + count)), 1):
                if n % 100 == 0:
                    print(f'{n}: {dict(tally["verdicts"])} ({time.time() - start:.0f}s)', flush=True)
    finally:
        if os.path.exists(rt):
            os.remove(rt)
    totals = {k: dict(v.most_common()) for k, v in tally.items()}
    json.dump(totals, open(os.path.join(out, f'totals-{first}.json'), 'w'), indent=1)
    print(json.dumps(totals['verdicts'], indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
