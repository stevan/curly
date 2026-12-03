#!/usr/bin/env python3
"""perl against itself: `split` where one value is wanted (`my $n = split
...`) against the length of the same split's list, over patterns drawn by
../st-models/split_model.py's generator (step 19's subset), each with
captures, over short subjects. Every pattern where the two differ is
printed, and whether it has a capturing group under a quantifier that
allows none (`?`, `*`, `{0,n}`, lazy or not).

    python3 docs/briefs/step20-review/st-split-count-unset/scan.py [COUNT] [SEED]
"""
import os
import random
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'st-models'))
import split_model as sm  # noqa: E402

PERL = os.environ.get('CURLY_PERL', 'perl')


def zero_quantified_group(p):
    # A capturing group, then a quantifier that allows no time round.
    for m in re.finditer(r'\((?!\?:)', p):
        depth, k = 0, m.start()
        while k < len(p):
            depth += p[k] == '(' and (k == 0 or p[k - 1] != '\\')
            depth -= p[k] == ')' and p[k - 1] != '\\'
            if depth == 0:
                break
            k += 1
        q = p[k + 1:k + 6]
        if q.startswith(('?', '*', '{0')):
            return True
    return False


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    r = random.Random(seed)
    cases = []
    while len(cases) < count:
        flags = ''.join(f for f in 'ms' if r.random() < 0.3)
        p, groups = sm.gen_pattern(r, False)
        if not groups or '(' not in p.replace('(?:', ''):
            continue
        s = ''.join(r.choice(sm.ALPHA) for _ in range(r.randint(1, 6)))
        cases.append((p, flags, s))
    lines = [f'{{ my $n = split /{p}/{f}, {sm.plit(s)}; my @l = split /{p}/{f}, {sm.plit(s)}; say $n == @l ? "=" : "$n " . scalar(@l); }}' for p, f, s in cases]
    with tempfile.NamedTemporaryFile('w', suffix='.pl', delete=False) as fh:
        fh.write('use v5.42;\n' + '\n'.join(lines) + '\n')
        path = fh.name
    out = subprocess.run(['env', '-i', 'PATH=/usr/bin:/bin', 'PERL_HASH_SEED=1', PERL, path], capture_output=True, text=True)
    os.unlink(path)
    got = out.stdout.split('\n')
    differ = with_zero = 0
    for (p, f, s), g in zip(cases, got):
        if g != '=':
            differ += 1
            z = zero_quantified_group(p)
            with_zero += z
            if differ <= 15 or not z:
                print(f'split /{p}/{f}, {sm.plit(s)}: one value {g.split()[0]}, list {g.split()[1]}', '' if z else '  <== no group under ? * {0,n}')
    print(f'patterns with a capturing group: {len(cases)}; scalar count differs from the list: {differ}; '
          f'of those, with a capturing group under a quantifier that allows none: {with_zero}')


if __name__ == '__main__':
    main()
