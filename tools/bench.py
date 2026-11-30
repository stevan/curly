#!/usr/bin/env python3
"""The benchmarks (D325): each program of bench/ run under perl 5.42 and
compiled by curlyc, at each of its sizes, and timed.

    python3 tools/bench.py [NAME ...] [--sizes A,B,C] [--reps N]
                           [--timeout S] [--quick] [--json PATH]

Every timed run is also a test: its output and exit status are held to
perl's at the same size, and a run that differs counts for nothing and
makes the exit status 1. The expected output is perl's, taken live, never
the compiler's (D7).

What is reported, at each size: CPU time (user and system, from wait4,
the best of the repeats), the ratio of curly's to perl's, and the peak
resident memory of each; and for each program, the growth of each one's
time with the size, as an exponent (the slope of log time over log size,
by least squares). Every program's work is linear in its size, or nearly
(a sort is n log n), so perl's exponent is about 1. A warning, not a
failure: curly's exponent more than GROWTH above perl's, which is a cost
that grows faster than perl's and is a bug whatever the machine; and a
run past the timeout. The exponent is not trusted when perl's smallest
run takes less than FLOOR seconds, and the report says so.

Not part of `make test` (D325): the tests use a virtual clock and never
real time, and a shared machine's timings move by tens of percent. The
compile time is reported apart from the run: perl pays for nothing ahead
of time, and curlyc pays for Node and the C compiler.

Each program is compiled with the driver as a user gets it (the program
at -O0, the runtime at -O1), and run with none of the collector's knobs
(D63) set, in a directory of its own, so a file a program writes is gone
after it.
"""

import argparse
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCH = os.path.join(ROOT, 'bench')
OUT = os.path.join(ROOT, 'build', 'bench')
PERL = os.environ.get('CURLY_PERL', 'perl')
KNOBS = ('CURLY_GC_STRESS', 'CURLY_GC_POISON', 'CURLY_HEAP_CAP', 'CURLY_TIME', 'CURLY_RE_PLAIN', 'CURLY_RT_OBJ')
GROWTH = 0.25   # curly's exponent above perl's by more than this is a warning
FLOOR = 0.05    # seconds: below this perl's run is mostly its start, and the exponent is noise
ONCE = 2.0      # seconds: a run longer than this is not repeated


def programs(names):
    found = []
    for f in sorted(os.listdir(BENCH)):
        if not f.endswith('.pl'):
            continue
        name = f[:-3]
        if names and name not in names:
            continue
        text = open(os.path.join(BENCH, f), encoding='utf-8').read()
        kind = re.search(r'(?m)^# bench: (micro|macro|port)$', text)
        sizes = re.search(r'(?m)^# sizes: ([\d ]+)$', text)
        if not kind or not sizes:
            sys.exit(f'bench: {f} has no "# bench: micro|macro|port" or "# sizes: N N N" line')
        found.append({'name': name, 'path': os.path.join(BENCH, f), 'kind': kind.group(1),
                      'sizes': [int(s) for s in sizes.group(1).split()]})
    missing = set(names) - {p['name'] for p in found}
    if missing:
        sys.exit(f'bench: no bench/{sorted(missing)[0]}.pl')
    return found


def env():
    e = {k: v for k, v in os.environ.items() if k not in KNOBS}
    return e


def launcher():
    """tools/bench-run.c, compiled into build/bench (see its comment for
    why the runs are not Python's own children)."""
    exe = os.path.join(OUT, 'bench-run')
    src = os.path.join(ROOT, 'tools', 'bench-run.c')
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        cc = os.environ.get('CURLY_CC', 'cc').split()
        subprocess.run(cc + ['-O1', '-o', exe, src], check=True)
    return exe


def run(launch, cmd, timeout, cwd):
    """One run: its stdout, stderr, exit status, CPU seconds and peak
    memory in bytes; or None past the timeout."""
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err, \
            tempfile.TemporaryDirectory() as tmp:
        result = os.path.join(tmp, 'result')
        p = subprocess.Popen([launch, result] + cmd, stdout=out, stderr=err, stdin=subprocess.DEVNULL,
                             cwd=cwd, env=env(), start_new_session=True)
        try:
            p.wait(timeout)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, 9)
            p.wait()
            return None
        if p.returncode != 0:
            sys.exit(f'bench: the launcher failed on {cmd}: {err.read().decode(errors="replace")}')
        code, user, system, rss = open(result).read().split()
        out.seek(0)
        err.seek(0)
        # ru_maxrss is in kilobytes on Linux and in bytes on macOS.
        return {'stdout': out.read(), 'stderr': err.read(), 'exit': int(code),
                'cpu': float(user) + float(system), 'rss': int(rss) * (1 if sys.platform == 'darwin' else 1024)}


def slope(points):
    """The least-squares slope of log time over log size."""
    if len(points) < 2:
        return None
    xs = [math.log(n) for n, _ in points]
    ys = [math.log(max(t, 1e-4)) for _, t in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    d = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / d if d else None


def machine():
    def first(cmd):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True)
            return (r.stdout or r.stderr).strip().split('\n')[0]
        except OSError as e:
            return str(e)
    head = first(['git', '-C', ROOT, 'rev-parse', 'HEAD'])
    dirty = first(['git', '-C', ROOT, 'status', '--porcelain', '--untracked-files=no'])
    return {'date': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'platform': platform.platform(),
            'machine': platform.machine(), 'cpus': os.cpu_count(),
            'cc': first((os.environ.get('CURLY_CC', 'cc')).split() + ['--version']),
            'perl': first([PERL, '-e', 'print $^V']), 'node': first(['node', '--version']),
            'commit': head + (' (with changes)' if dirty else '')}


def seconds(t):
    return '-' if t is None else f'{t:.3f}s'


def megabytes(b):
    return '-' if b is None else f'{b / 1e6:.1f}'


def main():
    ap = argparse.ArgumentParser(description='Curly against perl 5.42, timed (D325).')
    ap.add_argument('names', nargs='*', help='the programs of bench/ to run (all, by default)')
    ap.add_argument('--sizes', help='sizes to run at instead of each program\'s own, as A,B,C')
    ap.add_argument('--reps', type=int, default=3, help='runs at each size, the best kept (3)')
    ap.add_argument('--timeout', type=float, default=30, help='seconds a run may take (30)')
    ap.add_argument('--quick', action='store_true', help='the smallest size once: is each still accepted and agreeing')
    ap.add_argument('--json', default=os.path.join(OUT, 'results.json'), help='where to write every number (build/bench/results.json)')
    a = ap.parse_args()

    v = subprocess.run([PERL, '-e', 'print $^V'], capture_output=True, text=True).stdout
    if not v.startswith('v5.42'):
        sys.exit(f'bench: CURLY_PERL ({PERL}) is {v or "not a perl"}, not 5.42 (make doctor)')
    progs = programs(a.names)
    if a.sizes:
        for p in progs:
            p['sizes'] = [int(s) for s in a.sizes.split(',')]
    if a.quick:
        a.reps = 1
        for p in progs:
            p['sizes'] = p['sizes'][:1]

    os.makedirs(OUT, exist_ok=True)
    launch = launcher()
    rt = os.path.join(OUT, 'rt.o')
    if os.path.exists(rt):
        os.remove(rt)
    # The runtime is compiled once, by a first program, and not counted in its compile time.
    built = env() | {'CURLY_RT_OBJ': rt}
    results, failed, warned = [], 0, 0
    w = max([10] + [len(p['name']) for p in progs])
    print(f'perl {v}, cc {machine()["cc"]}, {a.reps} runs a size, best CPU time (user + system)\n')
    header = f'{"":{w}} {"size":>8} {"perl":>9} {"curly":>9} {"curly/perl":>10} {"perl MB":>8} {"curly MB":>8}'
    print(header)
    for p in progs:
        exe = os.path.join(OUT, p['name'])
        if not os.path.exists(rt):
            subprocess.run(['node', os.path.join(ROOT, 'bin', 'curlyc.ts'), '-o', exe, p['path']], env=built, capture_output=True)
        t0 = time.monotonic()
        c = subprocess.run(['node', os.path.join(ROOT, 'bin', 'curlyc.ts'), '-o', exe, p['path']], env=built, capture_output=True, text=True)
        compile_s = time.monotonic() - t0
        rec = {'name': p['name'], 'kind': p['kind'], 'compile': compile_s, 'sizes': []}
        results.append(rec)
        if c.returncode != 0:
            print(f'{p["name"]:{w}} FAILED to compile: {c.stderr.strip()}')
            rec['error'] = c.stderr.strip()
            failed += 1
            continue
        stop = {'perl': False, 'curly': False}
        for n in p['sizes']:
            best = {'perl': None, 'curly': None}
            note = ''
            with tempfile.TemporaryDirectory() as cwd:
                for r in range(a.reps):
                    for who, cmd in (('perl', [PERL, p['path'], str(n)]), ('curly', [exe, str(n)])):
                        if stop[who] or (r > 0 and best[who] and best[who]['cpu'] > ONCE):
                            continue
                        got = run(launch, cmd, a.timeout, cwd)
                        if got is None:
                            stop[who] = True
                            note += f'  {who} past {a.timeout:g}s'
                            warned += 1
                            continue
                        if best[who] is None or got['cpu'] < best[who]['cpu']:
                            best[who] = got
            pb, cb = best['perl'], best['curly']
            same = pb is not None and cb is not None and (pb['stdout'], pb['exit']) == (cb['stdout'], cb['exit'])
            if pb is not None and cb is not None and not same:
                failed += 1
                note += '  DIFFERS from perl'
                first = next((i for i, (x, y) in enumerate(zip(pb['stdout'].split(b'\n'), cb['stdout'].split(b'\n'))) if x != y), None)
                note += f' (exit {pb["exit"]} and {cb["exit"]}; line {first + 1 if first is not None else "count"};' \
                        f' {cb["stderr"].decode(errors="replace").strip()[:120]})'
            elif (pb and pb['exit']) or (cb and cb['exit']):
                note += f'  exit {pb and pb["exit"]} and {cb and cb["exit"]}'
            pt = pb['cpu'] if pb else None
            ct = cb['cpu'] if cb and same else None
            ratio = f'{ct / pt:.2f}x' if pt and ct else '-'
            print(f'{p["name"]:{w}} {n:>8} {seconds(pt):>9} {seconds(ct):>9} {ratio:>10} '
                  f'{megabytes(pb and pb["rss"]):>8} {megabytes(cb and cb["rss"]):>8}{note}')
            rec['sizes'].append({'size': n, 'perl': pt, 'curly': ct, 'same': same,
                                 'perl_rss': pb and pb['rss'], 'curly_rss': cb and cb['rss']})
        pg = slope([(s['size'], s['perl']) for s in rec['sizes'] if s['perl'] is not None])
        cg = slope([(s['size'], s['curly']) for s in rec['sizes'] if s['curly'] is not None])
        rec['growth'] = {'perl': pg, 'curly': cg}
        line = f'{"":{w}} compiled in {compile_s:.2f}s'
        if pg is not None and cg is not None:
            line += f'; time grows as size^{pg:.2f} under perl, size^{cg:.2f} here'
            smallest = rec['sizes'][0]['perl']
            if smallest is not None and smallest < FLOOR:
                line += f' (perl under {FLOOR}s at the smallest size: not to be trusted)'
            elif cg - pg > GROWTH:
                line += '  GROWS FASTER than perl'
                warned += 1
        print(line)

    timed = [r for r in results if r['sizes'] and r['sizes'][-1]['perl'] and r['sizes'][-1]['curly']]
    if timed and not a.quick:
        print()
        for kind in ('micro', 'macro', 'port', None):
            rs = [r['sizes'][-1]['curly'] / r['sizes'][-1]['perl'] for r in timed if kind in (None, r['kind'])]
            if rs:
                g = math.exp(sum(math.log(x) for x in rs) / len(rs))
                print(f'{kind or "all":6} geometric mean of curly/perl at the largest size: {g:.2f}x over {len(rs)}')
    os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
    with open(a.json, 'w') as f:
        json.dump({'machine': machine(), 'reps': a.reps, 'timeout': a.timeout, 'results': results}, f, indent=1)
    print(f'\n{len(progs)} programs; {failed} failed; {warned} warnings; every number in {os.path.relpath(a.json, ROOT)}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
