#!/usr/bin/env python3
"""perl against itself for split: each subject (characters up to U+00FF
only) as perl keeps it and after utf8::upgrade, over split_model.py's
patterns and limits, in a list, for one value, and assigned to scalars.
A string here has no such past (D24): two answers from perl would be one
the language cannot agree with.

    python3 docs/briefs/step20-review/st-models/split_pasts.py [COUNT] [SEED]
"""
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import split_model as sm  # noqa: E402

PERL = os.environ.get('CURLY_PERL', 'perl')


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    r = random.Random(seed)
    lines, cases = [], []
    alpha = [c for c in sm.ALPHA if ord(c) < 256] + ['\x85', '\xff', '\t']
    while len(cases) < count:
        c = sm.gen_case(r)
        pattern, flags, s, limit, kind, n = c
        s = ''.join(r.choice(alpha) for _ in range(r.randint(0, 8)))
        if 'i' in flags:
            s = ''.join(ch for ch in s if ord(ch) < 128)
        c = (pattern, flags, s, limit, kind, n)
        pat = sm.perl_pattern(c)
        lim = '' if limit is None else f', {limit}'
        vs = ', '.join(f'$v{k}' for k in range(n))
        lines.append(f'{{ my $p = {sm.plit(s)}; my $q = $p; utf8::upgrade($q); '
                     f'my $a = enc(split {pat}, $p{lim}); my $b = enc(split {pat}, $q{lim}); '
                     f'my $c = split {pat}, $p; my $d = split {pat}, $q; '
                     f'my ({vs}) = split {pat}, $p; my $e = enc({vs}); ({vs}) = split {pat}, $q; my $f = enc({vs}); '
                     f'say $a eq $b && $c == $d && $e eq $f ? "=" : "$a $b $c $d $e $f"; }}')
        cases.append(c)
    with tempfile.NamedTemporaryFile('w', suffix='.pl', delete=False) as fh:
        fh.write(sm.PRELUDE + '\n'.join(lines) + '\n')
        path = fh.name
    out = subprocess.run(['env', '-i', 'PATH=/usr/bin:/bin', 'PERL_HASH_SEED=1', PERL, path], capture_output=True, text=True)
    os.unlink(path)
    if out.stderr:
        print(out.stderr[:2000])
    got = out.stdout.split('\n')
    differ = 0
    for c, g in zip(cases, got):
        if g != '=':
            differ += 1
            print('PASTS', sm.perl_pattern(c), sm.plit(c[2]), c[3], '|', g)
    print(f'cases {len(cases)}; perl answers two ways (plain, upgraded): {differ}')


if __name__ == '__main__':
    main()
