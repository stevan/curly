#!/usr/bin/env python3
"""The independent review of step 17a: every case of a cases file under perl
5.42 and under the compiler (both.py), and a verdict a case: `same`,
`fault` (the program ends with a fault, having written to stdout nothing
perl did not), `refused`, or `WRONG`; `FAULT-AFTER-DIFFERENCE` is a fault
after stdout that perl does not have, and `COMPILER` the compiler itself
failing. A case is a program's body, or a dict with `p` and any of
`stdin`, `files`, `env`, `pre` (what stands before the body, `use v5.42;`
and `use experimental 'class';` by default).

    python3 docs/briefs/step17a-review/reader/drive.py docs/briefs/step17a-review/reader/cases3.py
    ... cases3.py --only N     # one case, shown
    ... cases3.py -f -r        # show the faults and the refusals too
    ... cases3.py -u           # list what is refused or faults where perl runs in silence
    ... cases3.py --nostress   # without a collection at every allocation

gen9.py takes SEEDS=LO-HI and N (programs a seed) from the environment.
README.md beside this directory has what was found."""
import sys, os, importlib.util
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from both import both
def one(c):
    if isinstance(c, str): c = {'p': c}
    return c, both(c['p'], stdin=c.get('stdin', b''), files=c.get('files'), env=c.get('env'), pre=c.get('pre', "use v5.42;\nuse experimental 'class';\n"), stress='--nostress' not in sys.argv)
def short(t):
    import re
    return re.sub(r'/[^ ]*/p\.pl', 'p.pl', repr(t))[:int(os.environ.get('CUT', '700'))]
def main():
    spec = importlib.util.spec_from_file_location('cases', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    cases = list(m.CASES)
    v_ = '-v' in sys.argv
    if '--only' in sys.argv: cases = [cases[int(sys.argv[sys.argv.index('--only') + 1])]]; v_ = True
    both('say 1;')
    counts = {}; faults = {}
    with ThreadPoolExecutor(int(os.environ.get('JOBS', '3'))) as ex:
        for i, (c, (v, P, C, src)) in enumerate(ex.map(one, cases)):
            counts[v] = counts.get(v, 0) + 1
            if v == 'fault':
                k = C[2].decode('utf-8', 'replace').split('fault: ')[-1].split(' at /')[0]; faults[k] = faults.get(k, 0) + 1
                # a fault after writing what perl does not write is a finding too
                if not (P[0] != 'TIMEOUT' and P[1].startswith(C[1])): v = 'FAULT-AFTER-DIFFERENCE'; counts[v] = counts.get(v, 0) + 1
            if '-u' in sys.argv and v in ('refused', 'fault') and P[0] == 0 and P[2] == b'': print(f'~~~ {i} {v}: ' + (C[1].decode().split('p.pl:')[-1].strip() if v == 'refused' else C[2].decode().split(' at /')[0])[:150])
            if v in ('WRONG', 'COMPILER', 'FAULT-AFTER-DIFFERENCE') or v_ or (v == 'fault' and '-f' in sys.argv) or (v == 'refused' and '-r' in sys.argv):
                print(f'=== {i} {v}\n' + src.split("class';\n", 1)[-1], end='')
                if v == 'refused': print('--- perl', short(P[:3]), '\n--- curly', C[1].decode().split('p.pl:')[-1].strip())
                else: print('--- perl ', short(P[:3]), '\n--- curly', short(C[:3]))
    print(counts); print(faults)
main()
