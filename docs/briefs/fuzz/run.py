#!/usr/bin/env python3
"""The differential fuzzer: programs from gen.py, compiled, run, and held
to perl 5.42 (README.md here).

    python3 docs/briefs/fuzz/run.py FIRST COUNT [--jobs N] [--out DIR] [--step N] [--stop]

Seeds FIRST to FIRST + COUNT - 1 (or COUNT of them, STEP apart: gen.py
writes a program about context alone for a seed of 7 mod 8). For each: the program is generated and
asked of the compiler (front.ts, one Node process per worker); a refusal
is counted by its message, the statement it names taken out, and the
program asked again, up to REPAIRS times. A program that compiles is
linked with one prebuilt runtime, run under the knobs of t/knobs.sh, and
perl is run plain under two hash seeds; the verdict is t/census.py's
judge (WARNS, perl warning where we are silent, counts as a finding).
A fault (LOUD) is counted by its message, the statement it names taken
out, and the program run again. Every WRONG, WARNS and CRASH is kept in
DIR/finds/ with its seed, and the totals go to DIR/totals-FIRST.json.
"""
import collections
import json
import os
import re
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
import gen
import census
import checks

REPAIRS = 40
LOUD_REPAIRS = 12
PERL = os.environ.get('CURLY_PERL', 'perl')
# The second oracle (D334): a program that declares a role is the roles
# perl's, as t/checks.py has it.
PERL_ROLES = os.environ.get('CURLY_PERL_ROLES', '/opt/perl-5.42-roles/bin/perl')
ROLE = re.compile(r'^role\s+[A-Z]', re.M)
OURS_LIMIT = 40
PERL_LIMIT = 15
SEEDS = ['1', '2']
# perl's warning at 100 calls deep, which the language does not give (D67)
DEEP = re.compile(rb'^Deep recursion on (anonymous )?subroutine.*\n', re.M)
ADDR = re.compile(rb'(?<=[A-Z]\()0x[0-9a-f]+(?=\))')


def norm(msg):
    """A message with its names and numbers made general, to count by."""
    m = re.sub(r' at \S+ line \d+\.\s*$', ' at line N', msg)
    m = re.sub(r"'[^']*'", "'_'", m)
    m = re.sub(r'[$@%]\w+', 'V', m)
    m = re.sub(r'\b\d+\b', 'N', m)
    m = re.sub(r'\bfn[a-z]\b', 'F', m)
    return m[:140]


class Worker:
    def __init__(self, n, out):
        self.dir = os.path.abspath(os.path.join(out, f'w{n}'))
        os.makedirs(self.dir, exist_ok=True)
        self.node = subprocess.Popen(['node', os.path.join(HERE, 'front.ts')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)

    def front(self, path):
        self.node.stdin.write(path + '\n')
        self.node.stdin.flush()
        line = self.node.stdout.readline()
        if not line:
            raise RuntimeError('front.ts died')
        return json.loads(line)


def run(argv, env, limit, stdin=b'', cwd=None):
    """t/checks.py's run_capped, with a limit on memory too: perl asked
    for an address's worth of a string (T351) is stopped, not let loose on
    a machine others share. 1 MB of output is a runaway here. A run is in
    CWD, a directory of its own (D282), with STDIN for its input."""
    import resource, signal, tempfile
    def cap():
        resource.setrlimit(resource.RLIMIT_FSIZE, (1 << 20, 1 << 20))
        resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err, tempfile.TemporaryFile() as inp:
        inp.write(stdin)
        inp.seek(0)
        try:
            r = subprocess.run(argv, env=env, stdin=inp, stdout=out, stderr=err, timeout=limit, preexec_fn=cap, cwd=cwd)
        except subprocess.TimeoutExpired:
            return None
        if r.returncode == -signal.SIGXFSZ:
            return 'runaway'
        out.seek(0)
        err.seek(0)
        return (r.returncode, out.read(), err.read())


def io_line(io):
    """A find's stdin, arguments and environment, as a comment its second
    line holds, for reduce.py and for whoever reads it."""
    if not io:
        return ''
    return '# io: ' + json.dumps({'stdin': io.get('stdin', b'').decode('latin-1'), 'args': io.get('args', []), 'env': io.get('env', {})}) + '\n'


def read_io(line):
    if not line.startswith('# io: '):
        return None
    j = json.loads(line[6:])
    return {'stdin': j['stdin'].encode('latin-1'), 'args': j['args'], 'env': j['env']}


def files(d):
    """What a run left in its directory: each file's name and bytes."""
    out = {}
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        if os.path.isfile(p):
            with open(p, 'rb') as f:
                out[n] = f.read()
    return out


def fresh(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.makedirs(base)
    return base


# perl and the program see one environment (D220, D223): the knobs too
BASE_ENV = {'PATH': '/usr/bin:/bin'}
# a hash's order shows only where a hash is iterated: otherwise one seed
HASHY = re.compile(r'%|keys|values|\beach\b')


def judge(perl, ours):
    """t/census.py's judge, and one case it does not meet: a fault after
    the program wrote to stderr, which is LOUD when what it wrote, stdout
    and stderr apart, is the start of what perl writes."""
    if any(p is None for p in perl):
        return 'UNJUDGED', 'perl does not end'
    if any(p[0] < 0 for p in perl):
        return 'UNJUDGED', f'perl is killed by signal {-perl[0][0]}'
    if ours not in (None, 'runaway') and ours[0] == 1:
        lines = ours[2].split(b'\n')
        if len(lines) >= 2 and lines[-1] == b'' and lines[-2].startswith(b'fault: ') and not ours[2].startswith(b'fault: '):
            before = b'\n'.join(lines[:-2]) + b'\n'
            p = perl[0]
            if p is not None and p[1].startswith(ours[1]) and p[2].startswith(before):
                return 'LOUD', lines[-2][7:].decode('utf-8', 'replace')
            return 'WRONG', f'it faults after writing what perl does not: {census.clip(ours[1])!r} {census.clip(ours[2])!r}'
    if None not in perl and len({p[1] for p in perl}) > 1 and ours not in (None, 'runaway') and ours[0] == 1 and ours[2].startswith(b'fault: '):
        # perl's output moves (an address used as a number, where the
        # language faulted first): what both of perl's runs print first
        common = os.path.commonprefix([p[1] for p in perl])
        if common.startswith(ours[1]):
            return 'LOUD', ours[2][7:].decode('utf-8', 'replace')
    return census.judge(perl, ours)


def trial(path, exe, io, knobs, work, text, tally=None):
    """The compiled program run twice, under the knobs and without them,
    and perl under one seed or two, each in a directory of its own under
    WORK with the program's stdin, arguments and environment (IO); and the
    verdict: run.judge's, CRASH for a run that says `internal:`, is killed
    or differs from the other run, WRONG for files left that differ."""
    io = io or {}
    stdin, args = io.get('stdin', b''), io.get('args', [])
    env = dict(BASE_ENV, **io.get('env', {}), **knobs)
    ours = run([exe] + args, env, OURS_LIMIT, stdin, fresh(os.path.join(work, 'ours')))
    ours_files = files(os.path.join(work, 'ours'))
    # the collector's pressure: the same binary with no knobs but the clock
    plain_env = dict(BASE_ENV, **io.get('env', {}), CURLY_TIME=knobs.get('CURLY_TIME', '1800000000'))
    plain = run([exe] + args, plain_env, OURS_LIMIT, stdin, fresh(os.path.join(work, 'plain')))
    plain_files = files(os.path.join(work, 'plain'))
    seeds = SEEDS if HASHY.search(text) else SEEDS[:1]
    perl = []
    for sd in seeds:
        perl.append(run([PERL_ROLES if ROLE.search(text) else PERL, path] + args, dict(env, PERL_HASH_SEED=sd), PERL_LIMIT, stdin, fresh(os.path.join(work, 'perl' + sd))))
    perl_files = files(os.path.join(work, 'perl' + seeds[0]))
    # perl prints an address where the language faults (D112): the
    # address moves from run to run, and the fault comes first anyway
    perl = [p if p in (None, 'runaway') else (p[0], ADDR.sub(b'0xADDR', p[1]), DEEP.sub(b'', ADDR.sub(b'0xADDR', p[2]))) for p in perl]
    if tally is not None:
        tally['runs_perl'] += len(seeds)
    crash = None
    # out of memory under the cap and not without it, or later: no finding
    if any(r not in (None, 'runaway') and b'fault: out of memory' in r[2] for r in (ours, plain)):
        return 'UNJUDGED', 'out of memory', ours
    for r in (ours, plain):
        if r not in (None, 'runaway') and (b'internal:' in r[2] or r[0] < 0):
            crash = f'exit {r[0]}: {census.clip(r[2])!r}'
    if crash is None and ours not in (None, 'runaway') and plain not in (None, 'runaway') and (ours != plain or ours_files != plain_files):
        crash = f'under the knobs and without them it differs: {census.clip(ours[1] + ours[2])!r} / {census.clip(plain[1] + plain[2])!r}'
    if crash:
        return 'CRASH', crash, ours
    if any(p not in (None, 'runaway') and b'Out of memory' in p[2] for p in perl):
        return 'UNJUDGED', 'perl runs out of memory', ours
    if 'runaway' in perl or ours == 'runaway':
        return 'UNJUDGED', 'runaway', ours
    verdict, why = judge(perl, ours)
    if verdict == 'SAME' and ours_files != perl_files:
        verdict, why = 'WRONG', f'the files it leaves differ: {sorted(ours_files)} {census.clip(repr(ours_files).encode())!r}, perl {census.clip(repr(perl_files).encode())!r}'
    if verdict == 'LOUD' and not perl[0][1].startswith(ours[1]):
        verdict = 'WRONG'
    if verdict == 'WRONG' and ours is None:
        verdict = 'CRASH'
    return verdict, why, ours


def one(seed, w, tally, out, knobs, rt):
    head, top = gen.generate(seed)
    path = os.path.join(w.dir, f's{seed}.pl')
    exe = path[:-3]
    found = []
    first = True
    last = ['REFUSED']
    loud_left = LOUD_REPAIRS
    for attempt in range(REPAIRS + LOUD_REPAIRS + 1):
        text, ranges = gen.render(head, top)
        with open(path, 'w') as f:
            f.write(text)
        j = w.front(path)
        if 'internal' in j:
            found.append(('CRASH', 'compiler: ' + j['internal'][:300], text))
            break
        if 'refused' in j:
            tally['refusals'][norm(j['refused'])] += 1
            if first:
                tally['refused_first'] += 1
            first = False
            if attempt >= REPAIRS or not gen.delete_at(top, ranges, j['line']):
                tally['gave_up'] += 1
                break
            continue
        tally['compiled'] += 1
        if first:
            tally['compiled_first'] += 1
        first = False
        cc = subprocess.run(['cc', '-O0', '-w', f'-I{ROOT}/runtime', '-o', exe, path + '.c', rt, '-lm'], capture_output=True, text=True)
        if cc.returncode != 0:
            found.append(('CRASH', 'cc: ' + cc.stderr[:300], text))
            break
        verdict, why, ours = trial(path, exe, top.get('io', {}), knobs, w.dir, text, tally)
        tally['verdicts'][verdict] += 1
        if last[0] == 'REFUSED':
            tally['first_run'][verdict] += 1
        last[0] = verdict
        if verdict == 'UNJUDGED':
            tally['unjudged'][why] += 1
            if why.startswith("perl's output moves"):
                found.append(('UNJUDGED', why, text))
        if verdict in ('WRONG', 'WARNS', 'CRASH'):
            found.append((verdict, why, text))
            break
        if verdict == 'LOUD':
            tally['faults'][norm(why)] += 1
            m = re.search(r' at \S+ line (\d+)\.\n?$', ours[2].decode('utf-8', 'replace'))
            if loud_left > 0 and m and gen.delete_at(top, ranges, int(m.group(1))):
                loud_left -= 1
                continue
        break
    tally['final'][last[0]] += 1
    tally['by_mode'][f'{gen.mode_of(seed)} {last[0]}'] += 1
    if os.environ.get('FUZZ_KEEP'):
        found.append(('KEEP', tally['verdicts'].most_common(1)[0][0] if tally['verdicts'] else '', text))
    for f in (exe, path + '.c'):
        if os.path.exists(f):
            os.unlink(f)
    for verdict, why, text in found:
        os.makedirs(os.path.join(out, 'finds'), exist_ok=True)
        name = os.path.join(out, 'finds', f'{verdict}-{seed}.pl')
        with open(name, 'w') as f:
            f.write(f'# {verdict}: {why}\n'.replace('\n', ' ')[:600] + '\n' + io_line(top.get('io')) + text)
        print(f'{verdict} seed {seed}: {why[:200]}', flush=True)
    tally['programs'] += 1


def main(argv):
    first, count = int(argv[0]), int(argv[1])
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 2
    out = argv[argv.index('--out') + 1] if '--out' in argv else 'build/fuzz'
    os.makedirs(out, exist_ok=True)
    rt = os.path.abspath(os.path.join(out, f'rt-{os.getpid()}.o'))
    subprocess.run(['cc', '-O1', '-c', '-w', f'-I{ROOT}/runtime', '-o', rt, f'{ROOT}/runtime/rt.c'], check=True)
    knobs = checks.knobs()
    tally = {'programs': 0, 'compiled': 0, 'compiled_first': 0, 'refused_first': 0, 'gave_up': 0,
             'runs_perl': 0, 'final': collections.Counter(), 'first_run': collections.Counter(), 'by_mode': collections.Counter(), 'verdicts': collections.Counter(), 'unjudged': collections.Counter(), 'refusals': collections.Counter(), 'faults': collections.Counter()}
    lock = threading.Lock()
    workers = [Worker(n, out) for n in range(jobs)]
    free = list(workers)
    start = time.time()

    stop = '--stop' in argv
    step = int(argv[argv.index('--step') + 1]) if '--step' in argv else 1

    def task(seed):
        if stop and (tally['verdicts']['WRONG'] or tally['verdicts']['CRASH']):
            return
        with lock:
            w = free.pop()
        try:
            one(seed, w, tally, out, knobs, rt)
        except Exception as e:
            print(f'ERROR seed {seed}: {e!r}', flush=True)
        finally:
            with lock:
                free.append(w)
            if tally['programs'] % 100 == 0:
                print(f'.. {tally["programs"]} programs, {dict(tally["verdicts"])}, {time.time() - start:.0f}s', flush=True)
                with lock:
                    save()

    def save():
        # the totals so far, so that a batch stopped part way still counts
        tally['seconds'] = round(time.time() - start)
        tally['first'] = first
        tally['count'] = count
        js = {k: (dict(v.most_common()) if isinstance(v, collections.Counter) else v) for k, v in tally.items()}
        with open(os.path.join(out, f'totals-{first}.json'), 'w') as f:
            json.dump(js, f, indent=1)
        return js

    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(task, range(first, first + count * step, step)))
    os.remove(rt)
    for w in workers:
        w.node.stdin.close()
    js = save()
    print(json.dumps({k: v for k, v in js.items() if k not in ('refusals', 'faults')}))
    print('refusals:', json.dumps(dict(collections.Counter(js['refusals']).most_common(25)), indent=1))
    print('faults:', json.dumps(dict(collections.Counter(js['faults']).most_common(15)), indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
