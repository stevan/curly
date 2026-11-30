#!/usr/bin/env python3
"""The benchmarks of grey-static's ports (D325): each bench/grey-NAME.pl is
made from bench/grey/NAME.pl, its scenario, and the classes of the example
it names, so that the classes are the examples' own text and cannot drift.

    python3 tools/grey-bench.py           # write every bench/grey-NAME.pl
    python3 tools/grey-bench.py --check   # fail if one is missing or stale

A scenario begins with its comment lines: `# bench:`, `# sizes:`, what it
measures, and two the generator reads and leaves out:

    # classes: examples/grey-flow.pl
    # with: bench/grey/network.pl          (optional, any number)

A file of bench/grey/ with no `# bench:` line is such a part, and makes no
program of its own.

The classes are the example's lines from its first that is not a comment
to the one before its tests (`# ---- Test::More` or `# ---- the tests`);
each `# with:` file follows them as it is, and then the scenario's code.
"""

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENARIOS = os.path.join(ROOT, 'bench', 'grey')
TESTS = re.compile(r'^# ---- (Test::More|the tests)')


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read().splitlines()


def classes(rel):
    lines = read(rel)
    start = next(i for i, l in enumerate(lines) if not l.startswith('#'))
    ends = [i for i, l in enumerate(lines) if TESTS.match(l)]
    if len(ends) != 1:
        sys.exit(f'grey-bench: {rel} has {len(ends)} lines that begin its tests, not one')
    return lines[start:ends[0]]


def generate(scenario):
    name = os.path.basename(scenario)[:-3]
    lines = read(os.path.relpath(scenario, ROOT))
    head = 0
    while head < len(lines) and lines[head].startswith('#'):
        head += 1
    header, body = lines[:head], lines[head:]
    source = [l.split(':', 1)[1].strip() for l in header if l.startswith('# classes:')]
    withs = [l.split(':', 1)[1].strip() for l in header if l.startswith('# with:')]
    if len(source) != 1:
        sys.exit(f'grey-bench: {scenario} names {len(source)} examples in "# classes:" lines, not one')
    kept = [l for l in header if not l.startswith(('# classes:', '# with:'))]
    out = kept + [
        f'# Made by tools/grey-bench.py from bench/grey/{name}.pl and the classes of',
        f'# {source[0]}' + (', with ' + ', '.join(withs) if withs else '') +
        ': edit those, not this, and run `make grey-bench`.',
    ]
    out += classes(source[0])
    for w in withs:
        out += read(w)
    out += body
    return os.path.join(ROOT, 'bench', f'grey-{name}.pl'), '\n'.join(out) + '\n'


def main(argv):
    check = '--check' in argv
    scenarios = sorted(glob.glob(os.path.join(SCENARIOS, '*.pl')))
    made = {}
    for s in scenarios:
        # A file with no "# bench:" line is a part, for a scenario's "# with:".
        if not re.search(r'(?m)^# bench: ', open(s, encoding='utf-8').read()):
            continue
        path, text = generate(s)
        made[path] = text
    bad = []
    for path, text in made.items():
        old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if old == text:
            continue
        if check:
            bad.append(f'{os.path.relpath(path, ROOT)} is {"missing" if old is None else "stale"}: run make grey-bench')
        else:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f'wrote {os.path.relpath(path, ROOT)}')
    # A bench/grey-*.pl with no scenario is one whose scenario was removed.
    for path in sorted(glob.glob(os.path.join(ROOT, 'bench', 'grey-*.pl'))):
        if path not in made:
            bad.append(f'{os.path.relpath(path, ROOT)} has no scenario in bench/grey/')
    for b in bad:
        print(f'grey-bench: {b}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
