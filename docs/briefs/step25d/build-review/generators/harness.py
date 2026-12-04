# harness.py: what every generator here runs a program through. A program is
# compiled by the build (ROOT, default the tree this file is in; CURLY_ROOT
# names a scratch copy with a rule broken, to see a generator go red); one
# that compiles is erased, and run once for each list of arguments under perl
# 5.42 on the erasure and as built with CURLY_TYPE_CHECK_ALL and
# CURLY_GC_STRESS. Its class is the worst of its runs:
#   refused   the compiler said no (exit 1, FILE:LINE:COL)
#   same      stdout and exit status are perl's, every run
#   fault     some run stopped on `fault:`, the rest the same
#   INTERNAL  `internal:` anywhere, or the compiler's own crash
#   loops     perl does not end in ten seconds; not run under the build
#   DIFFERS   a run that did not stop on a fault and is not perl's
# perl's stderr (its warnings) is not compared. Writes nothing in the tree.
import os, subprocess, sys, tempfile, hashlib, json
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('CURLY_ROOT') or os.path.abspath(os.path.join(HERE, '../../../../..'))
PERL = os.environ.get('CURLY_PERL', 'perl')
WORK = os.environ.get('WORK') or tempfile.mkdtemp()
RT = os.path.join(WORK, 'rt-' + hashlib.sha1(ROOT.encode()).hexdigest()[:8] + '.o')
ENV = dict(os.environ, CURLY_TYPE_CHECK_ALL='1', CURLY_GC_STRESS='1', CURLY_RT_OBJ=RT)
ORDER = ['refused', 'loops', 'same', 'fault', 'DIFFERS', 'INTERNAL']

def run(cmd, stdin=b'', env=None, cwd=None, timeout=10):
    try:
        p = subprocess.run(cmd, input=stdin, capture_output=True, env=env, cwd=cwd, timeout=timeout)
        return p.returncode, p.stdout.decode('utf8', 'replace'), p.stderr.decode('utf8', 'replace')
    except subprocess.TimeoutExpired:
        return -99, '', 'timeout'

def judge(name, text, argsets=((),), stdin=b'', perl=None):
    d = os.path.join(WORK, 'j' + hashlib.sha1((name + text).encode()).hexdigest()[:16])
    os.makedirs(d, exist_ok=True)
    src = os.path.join(d, 'p.pl')
    open(src, 'w').write(text)
    rc, out, err = run(['node', os.path.join(ROOT, 'bin/curlyc.ts'), '-o', 'bin', 'p.pl'], env=ENV, cwd=d, timeout=300)
    if rc == 1 and err.startswith('p.pl:'):
        return 'refused', err.strip()
    if rc != 0:
        return 'INTERNAL', 'compiler: ' + err.strip()[:400]
    rc, erased, err = run(['node', os.path.join(ROOT, 'bin/curlyc.ts'), '--erase', 'p.pl'], cwd=d, timeout=300)
    open(os.path.join(d, 'e.pl'), 'w').write(erased)
    worst, why = 'same', ''
    for args in argsets:
        prc, pout, perr = run([perl or PERL, 'e.pl', *args], stdin=stdin, cwd=d)
        if prc == -99: worst, why = 'loops', ''; break   # perl itself never ends: nothing to hold the build to
        crc, cout, cerr = run([os.path.join(d, 'bin'), *args], stdin=stdin, env=ENV, cwd=d)
        if crc == -99: k = 'DIFFERS'   # perl ended and the built program did not
        elif 'internal' in cerr or crc not in (0, 1, 255, prc):
            k = 'INTERNAL'
        elif crc == 1 and 'fault:' in cerr:
            k = 'fault'
        elif (crc, cout) == (prc, pout):
            k = 'same'
        else:
            k = 'DIFFERS'
        if ORDER.index(k) > ORDER.index(worst):
            worst, why = k, f'args {list(args)}: perl [{prc}] {pout!r} {perr.strip()[:200]!r}; built [{crc}] {cout!r} {cerr.strip()[:300]!r}'
    if worst in ('same', 'fault', 'loops'):
        for f in os.listdir(d): os.remove(os.path.join(d, f))
        os.rmdir(d)
    return worst, why

def table(programs, argsets=((),), jobs=None, keep=None, stdin=b''):
    """programs: (name, text) pairs. Prints the counts, and every INTERNAL and DIFFERS."""
    programs = list(programs)
    counts, bad, refusals, faults, typed = {}, [], {}, {}, []
    with ThreadPoolExecutor(jobs or os.cpu_count()) as ex:
        for (name, text), (k, why) in zip(programs, ex.map(lambda p: judge(p[0], p[1], argsets, stdin), programs)):
            counts[k] = counts.get(k, 0) + 1
            fam = name.split('|')[0]
            counts[fam + ' ' + k] = counts.get(fam + ' ' + k, 0) + 1
            if k in ('INTERNAL', 'DIFFERS'): bad.append((name, text, why))
            if k == 'refused':
                msg = why.split(': ', 1)[1] if ': ' in why else why
                import re
                msg = re.sub(r'\$\w+', '$V', msg)[:60]
                refusals[msg] = refusals.get(msg, 0) + 1
            if k == 'fault':
                import re
                m = re.search(r'fault: (.*?) at \S+ line', why)
                msg = re.sub(r'\$\w+', '$V', m[1] if m else why)[:70]
                faults[msg] = faults.get(msg, 0) + 1
                if msg.startswith('type:'): typed.append((name, text, why))
            if keep is not None: keep.append((name, k, why, text))
    print(f'{len(programs)} programs:', ', '.join(f'{k} {counts.get(k, 0)}' for k in ORDER))
    for k in sorted(c for c in counts if c not in ORDER): print('   ', k, counts[k])
    print('refusals by their first words:')
    for m, n in sorted(refusals.items(), key=lambda x: -x[1])[:15]: print(f'    {n:6d}  {m}')
    print('faults by their first words:')
    for m, n in sorted(faults.items(), key=lambda x: -x[1])[:15]: print(f'    {n:6d}  {m}')
    # A fault of a type is the program's own only if the place was not called proven: read each.
    for name, text, why in typed[:int(os.environ.get('SHOW_TYPED', '0'))]:
        print('-' * 70); print(name); print(why); print(text)
    for name, text, why in bad[:40]:
        print('#' * 70); print(name); print(why); print(text)
    return len(bad)
