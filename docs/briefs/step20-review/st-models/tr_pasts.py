#!/usr/bin/env python3
"""perl against itself for tr under /s: every case of tr_model.py's
generator with /s added, each string as perl keeps it and after
utf8::upgrade. Counts the cases perl answers two ways, by whether the
replacement (as the table has it: an empty one is the search list) holds
characters on both sides of U+0100.

    python3 docs/briefs/step20-review/st-models/tr_pasts.py [COUNT] [SEED]
"""
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tr_model as tm  # noqa: E402

PERL = os.environ.get('CURLY_PERL', 'perl')


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    r = random.Random(seed)
    cases, lines = [], []
    while len(cases) < count:
        c = tm.gen_case(r)
        if c is None:
            continue
        ssrc, search, rsrc, repl, flags, s = c
        flags = ''.join(sorted(set(flags.replace('r', '') + 's')))
        # Strings perl may keep as bytes: nothing past U+00FF.
        s = ''.join(ch for ch in s if ord(ch) < 256) or 'a'
        out = repl if repl else search
        mixed = 'c' not in flags and any(ord(ch) < 256 for ch in out) and any(ord(ch) > 255 for ch in out)
        op = f'tr/{ssrc}/{rsrc}/{flags}'
        lines.append(f'{{ my $s = {tm.plit(s)}; my $t = $s; utf8::upgrade($t); my $n = ($s =~ {op}); my $m = ($t =~ {op}); say enc($s) eq enc($t) && $n == $m ? "=" : enc($s) . " " . enc($t); }}')
        cases.append((op, s, mixed))
    with tempfile.NamedTemporaryFile('w', suffix='.pl', delete=False, encoding='utf-8') as fh:
        fh.write(tm.PRELUDE + '\n'.join(lines) + '\n')
        path = fh.name
    p = subprocess.run(['env', '-i', 'PATH=/usr/bin:/bin', 'PERL_HASH_SEED=1', PERL, path], capture_output=True, text=True)
    os.unlink(path)
    got = p.stdout.split('\n')
    tally = {(True, True): 0, (True, False): 0, (False, True): 0, (False, False): 0}
    for (op, s, mixed), g in zip(cases, got):
        two = g != '='
        tally[(mixed, two)] += 1
        if two and (tally[(mixed, two)] <= 5 or not mixed):
            print('PASTS', tm.plit(s), '=~', op, '|', g, '' if mixed else '<== replacement not mixed')
    print(f'cases {len(cases)}: mixed replacement {tally[(True, True)] + tally[(True, False)]}, of which perl answers two ways {tally[(True, True)]}; '
          f'not mixed {tally[(False, True)] + tally[(False, False)]}, of which two ways {tally[(False, True)]}')


if __name__ == '__main__':
    main()
