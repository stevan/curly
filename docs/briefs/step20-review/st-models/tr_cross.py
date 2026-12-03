#!/usr/bin/env python3
"""perl against itself for tr lists that map a character below U+0100 to
one past U+00FF (and, for contrast, lists that do not): each string, with
nothing past U+00FF, as perl keeps it and after utf8::upgrade. Prints the
cases perl answers two ways and a tally by shape.

    python3 docs/briefs/step20-review/st-models/tr_cross.py [COUNT] [SEED]
"""
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tr_model as tm  # noqa: E402

PERL = os.environ.get('CURLY_PERL', 'perl')
LOW = [('a', 'a'), ('b', 'b'), ('\\x{e9}', 'é'), ('\\x{ff}', 'ÿ'), (',', ','), ('\\x{80}', '\x80')]
LOWR = [('a-c', 'a', 'c'), ('\\x{e0}-\\x{ff}', 'à', 'ÿ'), ('\\x{7e}-\\x{82}', '\x7e', '\x82')]
HIGH = [('\\x{100}', 'Ā'), ('\\x{2022}', '•'), ('\\x{1F600}', '\U0001F600')]
HIGHR = [('\\x{100}-\\x{102}', 'Ā', 'Ă')]


def draw(r, n, wide):
    src, chars = '', []
    for _ in range(n):
        k = r.random()
        if k < 0.2:
            s, lo, hi = r.choice(LOWR + (HIGHR if wide else []))
            src += s
            chars += [chr(c) for c in range(ord(lo), ord(hi) + 1)]
        elif k < 0.6 or not wide:
            s, c = r.choice(LOW)
            src += s
            chars.append(c)
        else:
            s, c = r.choice(HIGH)
            src += s
            chars.append(c)
    return src, chars


def table(search, repl, flags):
    """Which characters below U+0100 become one past U+00FF."""
    if 'c' in flags:
        return bool(repl) and ord(repl[0]) > 255
    r = repl if repl or 'd' in flags else search
    seen = set()
    for i, ch in enumerate(search):
        if ch in seen:
            continue
        seen.add(ch)
        to = r[i] if i < len(r) else (None if 'd' in flags else r[-1])
        if ord(ch) < 256 and to is not None and ord(to) > 255:
            return True
    return False


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    r = random.Random(seed)
    cases, lines = [], []
    while len(cases) < count:
        flags = ''.join(f for f in 'cds' if r.random() < 0.3)
        ssrc, search = draw(r, r.randint(1, 4), True)
        if 'c' in flags:
            rsrc, repl = ('', []) if r.random() < 0.3 else r.choice(HIGH + LOW)
            repl = list(repl) if isinstance(repl, str) else repl
        else:
            rsrc, repl = draw(r, r.randint(0, 3), True)
            if len(repl) > len(search) or ('d' in flags and repl and len(repl) == len(search)):
                continue
        s = ''.join(r.choice(['a', 'b', 'c', ',', 'é', 'ã', 'ÿ', '\x80', '\t', 'z']) for _ in range(r.randint(1, 6)))
        op = f'tr/{ssrc}/{rsrc}/{flags}'
        cross = table(search, repl, flags)
        lines.append(f'{{ my $s = {tm.plit(s)}; my $t = $s; utf8::upgrade($t); my $n = ($s =~ {op}); my $m = ($t =~ {op}); say enc($s) eq enc($t) && $n == $m ? "=" : enc($s) . " " . enc($t); }}')
        cases.append((op, s, cross, flags))
    with tempfile.NamedTemporaryFile('w', suffix='.pl', delete=False, encoding='utf-8') as fh:
        fh.write(tm.PRELUDE + 'no warnings;\n' + '\n'.join(lines) + '\n')
        path = fh.name
    p = subprocess.run(['env', '-i', 'PATH=/usr/bin:/bin', 'PERL_HASH_SEED=1', PERL, path], capture_output=True, text=True)
    os.unlink(path)
    if p.returncode:
        print(p.stderr[:1000])
    got = p.stdout.split('\n')[1:] if False else p.stdout.split('\n')
    tally = {}
    shown = 0
    for (op, s, cross, flags), g in zip(cases, got):
        two = g != '='
        key = ('crosses' if cross else 'stays below', 's' in flags, 'c' in flags)
        a, b = tally.get(key, (0, 0))
        tally[key] = (a + 1, b + two)
        if two and (shown < 20 or not cross):
            shown += 1
            print('PASTS', tm.plit(s), '=~', op, '|', g, '' if cross else '<== no character below U+0100 becomes one past U+00FF')
    for key in sorted(tally):
        print(f'{key[0]:12} /s={int(key[1])} /c={int(key[2])}: {tally[key][0]} cases, perl answers two ways on {tally[key][1]}')


if __name__ == '__main__':
    main()
