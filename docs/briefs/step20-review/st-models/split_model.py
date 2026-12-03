#!/usr/bin/env python3
"""The review of step 20's proposal (split): a model of `split` as the
proposal states it, run against perl 5.42 over generated patterns,
subjects and limits.

    python3 docs/briefs/step20-review/st-models/split_model.py [COUNT] [SEED]

COUNT cases (default 3000), each a pattern of step 19's subset (D226,
less what D229 and D231 refuse), a subject over a small alphabet (`a b ,`,
a blank, a newline, `1`, U+00E9 and U+00A0, whose classes the matcher
model knows), a limit (none, 0, 1, 2, 3, -1) and flags (`i m s x`, `/i`
only over ASCII, D230). Each case is asked of perl in three places: where
a list is wanted (every field and capture, undef told from the empty
string), where one value is wanted (`my $n = split ...`), and assigned to
a list of N scalars (N from 1 to 3, the unseen limit of T891). A tenth of
the cases are string patterns instead: `' '` (awk's way, T893) or a string
of characters no pattern reads (Q6).

The matcher is the project's own model of step 19's, `t/models/rematch.py`
(a backtracking matcher in Python with perl's order), with its `notempty`:
a match of no length that ends where the search starts is refused, and the
matcher backtracks (T894). On it, `split` is the proposal's words, read
two ways where they can be read two ways:

  A, the words as written, one rule at a time:
     A-strip: "trailing empty fields go, and any undef among them" strips
       empty FIELDS and undef captures, and stops at a capture that is the
       empty string (FINDINGS F5);
     A-count: "how many fields" counts fields, not captures (F16);
     A-start: "the pattern `^` alone" is `^` as written (blanks under /x
       aside), not `(?:^)` (F6).
  B, perl's reading of the same words: every trailing element that is
     empty or undef goes, field or capture; the count is the list's
     length; `^` alone in any number of `(?:...)` is `/^/m`. B differs from
     perl only where perl's count where one value is wanted differs from
     its own list (F3).

Each pattern is put to step 19's front end first (classify.ts, as a match)
and kept only if taken; the empty pattern is kept, as split takes it.
Every difference from perl is printed with the program line that shows it
(SHOW of each reading, default 6); the totals are printed last. Nothing
here runs the compiler: step 20 is not built. The run of record is
`split-20000-seed5.txt` beside this file: 19,970 cases, three programs
each, perl warned on none; B 2, A-strip 693, A-count 1,667, A-start 62.
"""

import json
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 't', 'models'))
import rematch  # noqa: E402

PERL = os.environ.get('CURLY_PERL', 'perl')

# The subject's alphabet. rematch.py's classes know a b 1 é, the blank,
# the newline and U+00A0; the comma is in none of \d \w \s.
ALPHA = list('aab,,, \n1') + ['é', ' ']
ASCII = list('aab,,, \n1B')
rematch.WORD.update(set('abcABC1_é'))
rematch.SPACE.update({' ', '\n', ' '})

PRELUDE = r'''use v5.42;
no warnings 'void';
sub enc(@l) {
    my $o = scalar(@l) . ":";
    for my $x (@l) {
        if (defined $x) { $o .= "<" . join(".", map { ord } split //, $x) . ">"; }
        else { $o .= "u"; }
    }
    return $o;
}
'''


def plit(s):
    out = ''
    for ch in s:
        o = ord(ch)
        if ch.isascii() and ch.isalnum() or ch in ' ,_-':
            out += ch
        else:
            out += '\\x{%x}' % o
    return '"' + out + '"'


def enc(lst):
    o = '%d:' % len(lst)
    for x in lst:
        o += 'u' if x is None else '<' + '.'.join(str(ord(c)) for c in x) + '>'
    return o


class Gen:
    """A pattern of the subset, each piece known to be nullable or not,
    to keep a quantifier off what can be empty (D231) and a capture out of
    a repeated group (D231)."""

    def __init__(self, r, ascii_only):
        self.r = r
        self.ascii = ascii_only
        self.groups = 0
        self.closed = []

    def literal(self):
        pool = list('ab,,, 1') + ([] if self.ascii else ['\\x{e9}', '\\x{a0}'])
        c = self.r.choice(pool)
        return c

    def atom(self, depth, in_rep):
        r = self.r
        k = r.random()
        if k < 0.38:
            return self.literal(), False, False
        if k < 0.44:
            return '.', False, False
        if k < 0.52:
            neg = '^' if r.random() < 0.3 else ''
            items = ''.join(r.choice(['a', 'b', ',', ' ', 'a-c', '\\d', '\\s', '\\w', '1']) for _ in range(r.randint(1, 2)))
            return f'[{neg}{items}]', False, False
        if k < 0.62:
            return r.choice(['\\d', '\\w', '\\s', '\\D', '\\W', '\\S', '\\s', ' ']), False, False
        if k < 0.74:
            return r.choice(['^', '\\b', '\\B', '\\A', '\\z', '\\Z', '^']), True, False
        if k < 0.77 and self.closed:
            return '\\%d' % r.choice(self.closed), True, False
        if depth > 0:
            cap = not in_rep and r.random() < 0.6
            if cap:
                self.groups += 1
                n = self.groups
            body, nullable, hascap = self.alt(depth - 1, in_rep)
            if cap:
                self.closed.append(n)
                return f'({body})', nullable, True
            return f'(?:{body})', nullable, hascap
        return self.literal(), False, False

    def piece(self, depth):
        r = self.r
        # A repeated thing may not hold a capture: decide before drawing.
        a, nullable, hascap = self.atom(depth, False)
        if not nullable and r.random() < 0.35:
            inner_caps = a.count('(') - a.count('(?:')
            if hascap and not (a.startswith('(') and not a.startswith('(?:') and inner_caps == 1):
                return a, nullable, hascap
            q = r.choice(['*', '+', '?', '{2}', '{1,2}', '{0,2}'])
            if q != '{2}' and r.random() < 0.3:
                q += '?'
            return a + q, q[0] in '*?' or q.startswith('{0'), hascap
        return a, nullable, hascap

    def seq(self, depth, in_rep):
        r = self.r
        n = r.choice([0, 1, 1, 1, 2, 2, 3]) if depth < 2 else r.choice([1, 1, 2, 2, 3])
        parts, nullable, hascap = [], True, False
        for _ in range(n):
            p, pn, pc = self.piece(depth)
            parts.append(p)
            nullable = nullable and pn
            hascap = hascap or pc
        # A `$` is last, or before `)` or `|` (D229).
        if r.random() < 0.12:
            parts.append('$')
        return ''.join(parts), nullable, hascap

    def alt(self, depth, in_rep=False):
        r = self.r
        n = 1 if r.random() < 0.72 else 2
        out, nullable, hascap = [], False, False
        for _ in range(n):
            s, sn, sc = self.seq(depth, in_rep)
            out.append(s)
            nullable = nullable or sn
            hascap = hascap or sc
        return '|'.join(out), nullable, hascap


def gen_pattern(r, ascii_only):
    k = r.random()
    if k < 0.08:
        # The shapes perl reads as /^/m in split (T892), and their kin.
        return r.choice(['^', '(?:^)', '(?:(?:^))', '^|^', '(^)', '\\A', '^\\b']), 0
    if k < 0.12:
        return r.choice(['', '\\s+', ',', ', *', ' *', '\\s*', '\\b', '$', '\\z', '\\Z', ',$', 'a$', '(,)', '(,)?', '(a)|,', '|,', ',|', '(|,)']), None
    g = Gen(r, ascii_only)
    body, _, _ = g.alt(2)
    return body, g.groups


def count_groups(p):
    tree, groups = rematch.parse(p)
    return groups


SPACES = set('\t\n\x0b\x0c\r \x85\xa0                　')


def strip_for_start_only(p):
    """B's reading: `^` alone in any number of non-capturing groups."""
    while p.startswith('(?:') and p.endswith(')'):
        inner = p[3:-1]
        # balanced?
        depth = 0
        ok = True
        for ch in inner:
            depth += ch == '('
            depth -= ch == ')'
            if depth < 0:
                ok = False
                break
        if not ok or depth:
            break
        p = inner
    return p


rematch.SPACE.update(SPACES)


def split_model(pattern, flags, s, limit, reading, kind='re'):
    """The proposal's split. `limit` is None for none; `kind` is 're',
    'awk' or 'str' (a string of plain characters, that pattern)."""
    if s == '':
        return []
    pos = 0
    if kind == 'awk':
        while pos < len(s) and s[pos] in SPACES:
            pos += 1
        pattern, flags = '\\s+', ''
    if kind == 'str':
        pattern = ''.join('\\x{%x}' % ord(c) for c in pattern)
    start_only = pattern == '^' if 'start' in reading else strip_for_start_only(pattern) == '^'
    if start_only:
        flags += 'm'
    tree, groups = rematch.parse(pattern)
    search = rematch.matcher(tree, flags, s)
    out = []        # (value, is_field)
    lim = limit or 0
    found = 0
    while pos < len(s) and (lim <= 0 or found < lim - 1):
        got = search(pos, pos)
        if got is None:
            break
        k, e, caps = got
        out.append((s[pos:k], True))
        for n in range(1, groups + 1):
            out.append((s[caps[n][0]:caps[n][1]] if n in caps else None, False))
        found += 1
        pos = e
    if pos < len(s) or (out and lim != 0):
        out.append((s[pos:], True))
    elif lim == 0:
        if 'strip' in reading:
            while out and ((out[-1][1] and out[-1][0] == '') or out[-1][0] is None):
                out.pop()
        else:
            while out and (out[-1][0] is None or out[-1][0] == ''):
                out.pop()
    return out


# B is perl's reading; each A is one rule of the words as written, alone.
READINGS = {
    'B': set(),
    'A-strip': {'strip'},
    'A-count': {'count'},
    'A-start': {'start'},
}
SHOW = int(os.environ.get('SHOW', '6'))


def model_case(case, reading):
    pattern, flags, s, limit, kind, n = case
    lst = split_model(pattern, flags, s, limit, reading, kind)
    vals = [v for v, _ in lst]
    # Where one value is wanted: perl's count (B), the fields alone (A).
    lst0 = split_model(pattern, flags, s, None, reading, kind)
    count = sum(1 for _, f in lst0 if f) if 'count' in reading else len(lst0)
    # Assigned to n scalars, no limit written: n + 1.
    lstn = split_model(pattern, flags, s, n + 1, reading, kind)
    vn = [v for v, _ in lstn][:n]
    vn += [None] * (n - len(vn))
    return [enc(vals), str(count), enc(vn)]


def perl_pattern(case):
    pattern, flags, s, limit, kind, n = case
    if kind == 'awk':
        return "' '"
    if kind == 'str':
        return plit(pattern)
    src = pattern
    if 'x' in flags:
        src = src.replace(' ', '\\ ')
        src = ' ' + src.replace('|', ' | ') + ' '
    return f'/{src}/{flags}'


def perl_source(case):
    pattern, flags, s, limit, kind, n = case
    if kind == 'awk':
        pat = "' '"
    elif kind == 'str':
        pat = plit(pattern)
    else:
        src = pattern
        if 'x' in flags:
            src = src.replace(' ', '\\ ')
            src = ' ' + src.replace('|', ' | ') + ' '
        pat = f'/{src}/{flags}'
    lim = '' if limit is None else f', {limit}'
    subj = plit(s)
    vs = ', '.join(f'$v{k}' for k in range(n))
    return [
        f'say enc(split {pat}, {subj}{lim});',
        f'{{ my $c = split {pat}, {subj}; say $c; }}',
        f'{{ my ({vs}) = split {pat}, {subj}; say enc({vs}); }}',
    ]


def gen_case(r):
    k = r.random()
    if k < 0.06:
        kind = 'awk'
        pattern, flags = ' ', ''
        s = ''.join(r.choice(list('ab  \n') + [' ', ' ', '\x0b', '\t']) for _ in range(r.randint(0, 7)))
    elif k < 0.10:
        kind = 'str'
        pattern = r.choice([',', ', ', '  ', 'ab', ',,', '\t', 'a', '\n', ''])
        flags = ''
        s = ''.join(r.choice(ALPHA + ['\t']) for _ in range(r.randint(0, 8)))
    else:
        kind = 're'
        flags = ''.join(f for f in 'imsx' if r.random() < 0.3)
        ascii_only = 'i' in flags
        pattern, _ = gen_pattern(r, ascii_only)
        pool = ASCII if ascii_only else ALPHA
        s = ''.join(r.choice(pool) for _ in range(r.randint(0, 8)))
    limit = r.choice([None, None, None, 0, 1, 2, 3, -1])
    n = r.randint(1, 3)
    return (pattern, flags, s, limit, kind, n)


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    r = random.Random(seed)
    cases = []
    while len(cases) < count:
        c = gen_case(r)
        try:
            rematch.BUDGET[0] = 200000
            want = {rd: model_case(c, READINGS[rd]) for rd in READINGS}
        except (rematch.TooLong, RecursionError):
            continue
        finally:
            rematch.BUDGET[0] = 10 ** 12
        cases.append((c, want))
    # Keep only the patterns step 19's front end takes as a match (the
    # subset, D226 to D239), asked of the compiler itself.
    progs = []
    for c, _ in cases:
        pattern, flags, s, limit, kind, n = c
        src = perl_pattern(c)
        progs.append(f'use v5.42;\nmy $s = "x";\nmy @r = ($s =~ {src});\n' if kind == 're' else 'use v5.42;\n')
    cl = subprocess.run(['node', os.path.join(ROOT, 'docs', 'briefs', 'step19-review', 'classify.ts')],
                        input=json.dumps(progs), capture_output=True, text=True, cwd=ROOT)
    verdicts = json.loads(cl.stdout)
    refused = {}
    kept = []
    for (c, want), v in zip(cases, verdicts):
        if v and c[0] != '':
            refused[v.split(':')[0][:70]] = refused.get(v.split(':')[0][:70], 0) + 1
        if not v or c[0] == '':
            kept.append((c, want))
    print(f'drawn {len(cases)}, refused by step 19 as a match {len(cases) - len(kept)}:',
          ', '.join(f'{k} ({n})' for k, n in sorted(refused.items(), key=lambda x: -x[1])[:6]))
    cases = kept
    diffs = {rd: 0 for rd in READINGS}
    warned = 0
    shown = {rd: 0 for rd in READINGS}
    batch = 300
    for b in range(0, len(cases), batch):
        part = cases[b:b + batch]
        lines = []
        for c, _ in part:
            lines += perl_source(c)
        src = PRELUDE + '\n'.join(lines) + '\n'
        with tempfile.NamedTemporaryFile('w', suffix='.pl', delete=False) as f:
            f.write(src)
            path = f.name
        p = subprocess.run(['env', '-i', 'PATH=/usr/bin:/bin', 'PERL_HASH_SEED=1', PERL, path], capture_output=True, text=True)
        os.unlink(path)
        got = p.stdout.split('\n')
        base = PRELUDE.count('\n') + 1
        warned_lines = set()
        for w in p.stderr.splitlines():
            if ' line ' in w:
                try:
                    ln = int(w.rsplit(' line ', 1)[1].split('.')[0].split(',')[0])
                    warned_lines.add(ln)
                except ValueError:
                    pass
            else:
                print('perl:', w)
        for i, (c, want) in enumerate(part):
            g = got[3 * i:3 * i + 3]
            lns = {base + 3 * i, base + 3 * i + 1, base + 3 * i + 2}
            if lns & warned_lines:
                warned += 1
                print('WARNS', perl_source(c)[0])
                continue
            for rd in READINGS:
                if g != want[rd]:
                    diffs[rd] += 1
                    if shown[rd] < SHOW:
                        shown[rd] += 1
                        for k in range(3):
                            if g[k] != want[rd][k]:
                                print(f'DIFF {rd}', perl_source(c)[k], 'perl', g[k], 'model', want[rd][k])
    print(f'cases {len(cases)} (three programs each), perl warned on {warned}; cases that differ from perl, by reading: ' + ', '.join(f'{rd} {diffs[rd]}' for rd in READINGS))


if __name__ == '__main__':
    main()
