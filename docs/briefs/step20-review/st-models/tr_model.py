#!/usr/bin/env python3
"""The review of step 20's proposal (tr): a model of `tr` as the proposal
states it, run against perl 5.42 over generated lists, flags and strings;
and perl against itself, each string as perl keeps it and after
`utf8::upgrade`, since a string here has no such past (D24) and two answers
from perl are one the language cannot agree with.

    python3 docs/briefs/step20-review/st-models/tr_model.py [COUNT] [SEED]

COUNT cases (default 4000). Each is a `tr` the proposal takes: lists of
characters, ranges upward, escapes (`\\n \\t \\x41 \\x{..} \\0 \\101`
`\\N{U+..}`, a backslash before `-`, `\\` or `/`), a `-` first or last;
flags from `c d s r`; no replacement longer than the search list, no `/d`
with a replacement as long, under `/c` a replacement of at most one
character (Q8). Each runs on a string of characters drawn from the lists
and round them (U+0000, `-`, a newline, U+00E9, U+0100, U+1F600), in a
place, and the program prints the string after (or the `/r` result), the
count, and the same for an upgraded copy.

The model is the proposal's words:

  each character of SEARCH becomes the one at its place in REPLACEMENT,
  the last repeated when the replacement is shorter; an empty replacement
  is the search list again (but under /d, where it deletes: the words say
  otherwise, T904's own row shows it); a character given twice takes its
  first place; /d deletes those past the replacement's end; /s makes a run
  of one character that came out of the table one character (a run in
  what comes out: a deleted character does not end it, one left alone
  does); /c is every character not in SEARCH.

/c with /d and a replacement of one character is read two ways: A, every
character not in SEARCH becomes that character (the proposal rejects
perl's table by places in the complement, Q8); B, perl's: the first
character not in SEARCH (U+0000 unless it is listed) becomes it, and every
other is deleted.

Printed: every difference from perl (model against perl, and perl's plain
string against its upgraded one), every case perl warns on, and totals.
The run of record is `tr-12000-seed3.txt` beside this file: 12,000 cases,
perl warned on none, two answers from perl on none; reading A 685 (every
one /cd with one character, FINDINGS F4), reading B 0. Seeds 1 and 2
(2,000 and 8,000 cases) gave reading B one difference each, both perl
answering two ways under /s with a replacement that crosses U+0100 (F1).
"""

import os
import random
import subprocess
import sys
import tempfile

PERL = os.environ.get('CURLY_PERL', 'perl')

PRELUDE = r'''use v5.42;
no warnings 'void';
sub enc($x) { "<" . join(".", map { ord } split //, $x) . ">" }
'''

# Items of a list: (source, [characters]); a range is drawn separately.
ITEMS = [(c, [c]) for c in 'abcxyz019AB_ ,.!'] + [
    ('\\n', ['\n']), ('\\t', ['\t']), ('\\x41', ['A']), ('\\x{e9}', ['é']), ('\\x{100}', ['Ā']),
    ('\\x{1F600}', ['\U0001F600']), ('\\000', ['\x00']), ('\\101', ['A']), ('\\N{U+42}', ['B']), ('\\-', ['-']),
    ('\\\\', ['\\']), ('\\/', ['/']), ('\\x{101}', ['ā']), ('\\e', ['\x1b']), ('\\r', ['\r']),
]
RANGES = [('a-c', 'a', 'c'), ('x-z', 'x', 'z'), ('0-9', '0', '9'), ('A-C', 'A', 'C'), ('\\x00-\\x1f', '\x00', '\x1f'),
          ('\\t-\\r', '\t', '\r'), ('a-a', 'a', 'a'), ('\\x{e0}-\\x{ff}', 'à', 'ÿ'),
          ('\\x{100}-\\x{102}', 'Ā', 'Ă'), ('!--', '!', '-'), ('b-\\x{e9}', 'b', 'é'),
          ('\\N{U+41}-\\N{U+43}', 'A', 'C'), ('\\x{1F600}-\\x{1F602}', '\U0001F600', '\U0001F602'), ('y-\\x{101}', 'y', 'ā')]
SUBJECT = list('abcxyzA019-_ ,.\n') + ['\x00', 'é', 'ÿ', 'Ā', 'ā', '\U0001F600', '\U0001F601', 'q', 'B', '\t', '\x0b', '\x1b']


def gen_list(r, size):
    src, chars = '', []
    for _ in range(size):
        if r.random() < 0.25:
            s, lo, hi = r.choice(RANGES)
            src += s
            chars += [chr(k) for k in range(ord(lo), ord(hi) + 1)]
        else:
            s, cs = r.choice(ITEMS)
            src += s
            chars += cs
    # A `-` first or last is itself (T907).
    k = r.random()
    if k < 0.06:
        src, chars = '-' + src, ['-'] + chars
    elif k < 0.12 and src and not src.endswith('\\'):
        src, chars = src + '-', chars + ['-']
    return src, chars


def model(search, repl, flags, s, reading):
    c, d, sq = 'c' in flags, 'd' in flags, 's' in flags
    table = {}
    if not c:
        r = list(repl) if (repl or d) else list(search)
        for i, ch in enumerate(search):
            if ch in table:
                continue
            if i < len(r):
                table[ch] = r[i]
            elif d:
                table[ch] = None
            else:
                table[ch] = r[-1]
        lookup = lambda ch: table.get(ch, 'unmapped')
    else:
        inset = set(search)
        if not repl and not d:
            lookup = lambda ch: 'unmapped' if ch in inset else ch
        elif not repl:
            lookup = lambda ch: 'unmapped' if ch in inset else None
        elif not d:
            lookup = lambda ch: 'unmapped' if ch in inset else repl[0]
        elif reading == 'A':
            lookup = lambda ch: 'unmapped' if ch in inset else repl[0]
        else:
            first = min(k for k in range(0x110000) if chr(k) not in inset)
            lookup = lambda ch: 'unmapped' if ch in inset else (repl[0] if ord(ch) == first else None)
    out, count, prev = [], 0, None
    for ch in s:
        m = lookup(ch)
        if m == 'unmapped':
            out.append(ch)
            prev = None
            continue
        count += 1
        if m is None:
            continue
        if sq and prev == m:
            continue
        out.append(m)
        prev = m
    return ''.join(out), count


def plit(s):
    return '"' + ''.join(ch if ch.isascii() and ch.isalnum() else '\\x{%x}' % ord(ch) for ch in s) + '"'


def enc(s):
    return '<' + '.'.join(str(ord(ch)) for ch in s) + '>'


def gen_case(r):
    flags = ''.join(f for f in 'cdsr' if r.random() < 0.3)
    ssrc, search = gen_list(r, r.randint(0, 3))
    if 'c' in flags:
        k = r.random()
        rsrc, repl = ('', []) if k < 0.5 else r.choice(ITEMS)
    else:
        rsrc, repl = gen_list(r, r.randint(0, 3)) if r.random() < 0.75 else ('', [])
        # The refusals of Q8: longer than the search list; /d with one as long.
        if len(repl) > len(search) or ('d' in flags and repl and len(repl) == len(search)):
            return None
    # Every range drawn goes upward, and no `-` is drawn hard after a
    # range but last (perl's `Ambiguous range`, a finding by hand).
    s = ''.join(r.choice(SUBJECT + search[:6]) for _ in range(r.randint(1, 7)))
    return (ssrc, search, rsrc, repl, flags, s)


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    r = random.Random(seed)
    cases = []
    while len(cases) < count:
        c = gen_case(r)
        if c is None:
            continue
        cases.append(c)
    diff = {'A': 0, 'B': 0}
    shown = {'A': 0, 'B': 0}
    pasts = warned = died = 0
    batch = 400
    for b in range(0, len(cases), batch):
        part = cases[b:b + batch]
        lines = []
        for (ssrc, search, rsrc, repl, flags, s) in part:
            op = f'tr/{ssrc}/{rsrc}/{flags}'
            if 'r' in flags:
                lines.append(f'{{ my $s = {plit(s)}; my $t = $s; utf8::upgrade($t); my $x = ($s =~ {op}); my $y = ($t =~ {op}); say enc($x), " ", enc($y), " ", enc($s); }}')
            else:
                lines.append(f'{{ my $s = {plit(s)}; my $t = $s; utf8::upgrade($t); my $n = ($s =~ {op}); my $m = ($t =~ {op}); say enc($s), " $n ", enc($t), " $m"; }}')
        src = PRELUDE + '\n'.join(lines) + '\n'
        with tempfile.NamedTemporaryFile('w', suffix='.pl', delete=False, encoding='utf-8') as f:
            f.write(src)
            path = f.name
        p = subprocess.run(['env', '-i', 'PATH=/usr/bin:/bin', 'PERL_HASH_SEED=1', PERL, path], capture_output=True, text=True)
        os.unlink(path)
        if p.returncode != 0:
            print('perl died on a batch:', p.stderr[:500])
            died += 1
            continue
        got = p.stdout.split('\n')
        base = PRELUDE.count('\n') + 1
        wl = {}
        for w in p.stderr.splitlines():
            if ' line ' in w:
                try:
                    wl[int(w.rsplit(' line ', 1)[1].split('.')[0])] = w
                except ValueError:
                    print('perl:', w)
            else:
                print('perl:', w)
        for i, (ssrc, search, rsrc, repl, flags, s) in enumerate(part):
            op = f'tr/{ssrc}/{rsrc}/{flags}'
            if base + i in wl:
                warned += 1
                print('WARNS', plit(s), '=~', op, '|', wl[base + i])
                continue
            g = got[i].split(' ')
            if 'r' in flags:
                plain, upg = g[0], g[1]
            else:
                plain, upg = g[0] + ' ' + g[1], g[2] + ' ' + g[3]
            if plain != upg:
                pasts += 1
                print('PASTS', plit(s), '=~', op, '| plain', plain, '| upgraded', upg)
            for rd in 'AB':
                out, n = model(search, repl, flags, s, rd)
                want = enc(out) if 'r' in flags else f'{enc(out)} {n}'
                if want != plain:
                    diff[rd] += 1
                    if shown[rd] < 12:
                        shown[rd] += 1
                        print(f'DIFF {rd}', plit(s), '=~', op, '| perl', plain, '| model', want)
    print(f'cases {len(cases)}; perl warned on {warned}; perl answers two ways (plain, upgraded) on {pasts}; '
          f'the model differs from perl: reading A {diff["A"]}, reading B {diff["B"]}; batches perl died on {died}')


if __name__ == '__main__':
    main()
