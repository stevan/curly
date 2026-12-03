#!/usr/bin/env python3
"""A model of s/// built on the list /g's matches, held to perl 5.42.

The proposal (PLAN.md, step 20) says: s///g replaces exactly the matches a
list /g finds (T897), $1 to $9 and $& in the replacement are the groups of
the match being replaced, a group that took no part is undef, and the value
is the count, or false for none; /r gives the new string. This writes the
model's answer from t/models/rematch.py's own matcher (its `matcher` and the
list /g loop of `match_list`, nothing of the compiler's), runs perl over the
same cases, and counts every difference. Each case is run four ways:

  G  $t =~ s/PAT/CODE/FLAGSge, CODE giving <$&|$1|$2...> (u for an undef
     group); the value (F for false) and the new string
  O  the same without /g: the first match only
  R  $s =~ s/PAT/CODE/FLAGSger: the new string, and $s unchanged
  I  $t =~ s/PAT/<$&|$1|$2>/FLAGSg, interpolated (no /e), only where the
     model says every group took part in every match (perl warns otherwise)

and, in perl alone, the offsets of a `while (m//g)` loop against the
offsets the s///g's code saw: the claim of T897 without any model.

    python3 docs/briefs/step20-review/ss-model/subst_model.py [COUNT] [SEED]

Run for the review (2026-12-03, perl 5.42.0): COUNT 4000, SEEDS 1 to 5,
20000 patterns, 382468 lines (80000 each of G, O, R and P, 62468 of I),
0 differences; about seventy seconds on four cores. Made to fail first,
each way red: split's rule for empty matches in place of /g's (1128 of
19126 lines at 1000 patterns, seed 7), the groups of the match before
(1214), 0 in place of false for none (3626).

Half the patterns are rematch.gen_pattern's (step 19's subset by
construction: no group in a repeat, backreferences to closed groups,
anchors, classes, lazy counts), half gen_groups' below (several groups side
by side and in alternatives, some empty, some counted); flags any of
i m s x (i over ASCII subjects, D230). Subjects are drawn mostly from the
pattern's own characters.
"""
import os
import random
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 't', 'models'))
import rematch  # noqa: E402

PERL = os.environ.get('CURLY_PERL', 'perl')


def enc(s):
    return '.'.join(str(ord(c)) for c in s)


def model(pattern, flags, s, glob):
    tree, groups = rematch.parse(pattern)
    search = rematch.matcher(tree, flags, s)
    out, start, notempty = [], 0, -1
    found = []
    while True:
        got = search(start, notempty)
        if got is None:
            break
        k, e, caps = got
        gs = [s[caps[n][0]:caps[n][1]] if n in caps else None for n in range(1, groups + 1)]
        found.append((k, e, gs))
        if not glob:
            break
        start, notempty = e, (e if k == e else -1)
    return groups, found


def assemble(s, found, repl):
    out, last = '', 0
    for k, e, gs in found:
        out += s[last:k] + repl(s[k:e], gs)
        last = e
    return out + s[last:]


def rec(whole, gs):
    return '<' + whole + ''.join('|' + ('u' if g is None else g) for g in gs) + '>'


def code(groups):
    parts = ['"<"', '$&'] + [f'"|" . (defined ${n} ? ${n} : "u")' for n in range(1, groups + 1)] + ['">"']
    return ' . '.join(parts)


def gen_groups(r, ascii_only):
    """Patterns with several groups side by side and in alternatives, so
    that a match sets some groups and leaves others undef, and empty
    matches come under /g: `(a*)(b)?|(c)`, `^(\\w)(\\d*?)`, `(a|)(\\1)`."""
    closed = []
    count = [0]
    lits = 'abcB 1_-' if ascii_only else 'abcB 1_-\u00e9'

    def atom():
        k = r.random()
        if k < 0.45:
            c = r.choice(lits)
            return {'\u00e9': '\\x{e9}', '-': '\\-'}.get(c, c), True
        if k < 0.55:
            return '.', True
        if k < 0.7:
            return r.choice(['\\d', '\\w', '\\s', '\\W', '[ab]', '[^a]', '[a-c1]']), True
        if k < 0.8:
            # (`$` only last, where perl cannot read `$\\` or `$)` as a variable.)
            return r.choice(['^', '\\b', '\\B', '\\A', '\\z', '\\Z']), False
        if k < 0.88 and closed:
            return f'\\{r.choice(closed)}', False
        return r.choice(lits).replace('-', '\\-'), True

    def quant(a, solid):
        if solid and r.random() < 0.45:
            q = r.choice(['*', '+', '?', '{2}', '{0,2}', '{1,}'])
            if r.random() < 0.3 and q != '{2}':
                q += '?'
            return a + q
        return a

    def seq(n):
        return ''.join(quant(*atom()) for _ in range(n))

    def group():
        count[0] += 1
        n = count[0]
        body = '|'.join(seq(r.randint(0, 2)) for _ in range(r.choice([1, 1, 2])))
        closed.append(n)
        g = f'({body})'
        # A group whose body cannot be empty may take a count of its own.
        if r.random() < 0.3 and body and '|' not in body and all(ch not in body for ch in '*?^$\\') and '{0' not in body:
            g += r.choice(['?', '*', '+', '??'])
        return g

    def branch():
        return ''.join(group() if r.random() < 0.6 else quant(*atom()) for _ in range(r.randint(1, 4)))

    body = '|'.join(branch() for _ in range(r.choice([1, 1, 2, 3])))
    return body + '$' if r.random() < 0.1 else body


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    r = random.Random(seed)
    cases = []
    while len(cases) < count:
        flags = ''.join(f for f in 'imsx' if r.random() < 0.3)
        ascii_only = 'i' in flags
        pattern = rematch.gen_pattern(r, ascii_only=ascii_only) if r.random() < 0.5 else gen_groups(r, ascii_only)
        # A backreference with a digit after it, `\\1` then `1`, is octal
        # `\\11` to perl and a backreference to the model: not this test's.
        if re.search(r'\\[1-9][0-9]', pattern):
            continue
        try:
            tree, groups = rematch.parse(pattern)
        except Exception:
            continue
        if groups > 9:
            continue
        src = pattern
        if 'x' in flags:
            src = ' ' + pattern.replace(' ', '\\ ').replace('|', ' | ') + ' '
        pool = rematch.ASCII if ascii_only else rematch.ALPHA
        # Subjects of the pattern's own characters, mostly, so that the
        # matches are many, empty and not, and groups take part or not.
        own = [c for c in pattern if c in pool] or list(pool)
        mix = own * 3 + list(pool)
        subjects = [''.join(r.choice(mix) for _ in range(r.randint(0, 14))) for _ in range(4)]
        rematch.BUDGET[0] = 300000
        try:
            want = [(s, model(pattern, flags, s, True), model(pattern, flags, s, False)) for s in subjects]
        except (rematch.TooLong, RecursionError):
            continue
        finally:
            rematch.BUDGET[0] = 10 ** 12
        cases.append((pattern, src, flags, groups, want))

    prelude = ['use v5.42;', 'use utf8;', 'use open ":std", ":encoding(UTF-8)";',
               'sub enc($s) { join ".", map { ord } split //, $s }']
    # One program a chunk of patterns: perl looks a lexical up through every
    # one declared in a file before it, so one file of them all takes
    # minutes to compile.
    chunks = []
    expect = []
    for at in range(0, len(cases), 200):
        lines = list(prelude)
        for ci in range(at, min(at + 200, len(cases))):
            pattern, src, flags, groups, want = cases[ci]
            c = code(groups)
            for si, (s, (g, fg), (_, fo)) in enumerate(want):
                lit = rematch.lit(s)
                tag = f'{ci}.{si}'
                # G: /g with /e
                lines.append(f'{{ my $t = {lit}; my $n = ($t =~ s/{src}/{c}/{flags}ge); say "G{tag} ", ($n eq "" ? "F" : $n), " ", enc($t); }}')
                expect.append(f'G{tag} ' + (str(len(fg)) if fg else 'F') + ' ' + enc(assemble(s, fg, rec)))
                # O: once
                lines.append(f'{{ my $t = {lit}; my $n = ($t =~ s/{src}/{c}/{flags}e); say "O{tag} ", ($n eq "" ? "F" : $n), " ", enc($t); }}')
                expect.append(f'O{tag} ' + ('1' if fo else 'F') + ' ' + enc(assemble(s, fo, rec)))
                # R: /r
                lines.append(f'{{ my $s = {lit}; my $r = $s =~ s/{src}/{c}/{flags}ger; say "R{tag} ", enc($r), " ", enc($s); }}')
                expect.append(f'R{tag} ' + enc(assemble(s, fg, rec)) + ' ' + enc(s))
                # I: interpolated, where every group took part in every match
                if all(x is not None for _, _, gs in fg for x in gs):
                    ins = '<$&' + ''.join(f'|${n}' for n in range(1, groups + 1)) + '>'
                    lines.append(f'{{ my $t = {lit}; my $n = ($t =~ s/{src}/{ins}/{flags}g); say "I{tag} ", ($n eq "" ? "F" : $n), " ", enc($t); }}')
                    expect.append(f'I{tag} ' + (str(len(fg)) if fg else 'F') + ' ' + enc(assemble(s, fg, rec)))
                # P: perl alone, while (m//g) against what s///g's code saw
                lines.append(f'{{ my $s = {lit}; my @a; while ($s =~ /{src}/{flags}g) {{ push @a, "$-[0],$+[0]" }} my @b; (my $t = $s) =~ s/{src}/push(@b, "$-[0],$+[0]") ? "" : ""/{flags}ge; say "P{tag} ", ("@a" eq "@b" ? "same" : "differ @a | @b"); }}')
                expect.append(f'P{tag} same')
        chunks.append(lines)

    env = {'PATH': '/usr/bin:/bin', 'PERL_HASH_SEED': '1'}

    def run(lines):
        with tempfile.NamedTemporaryFile('w', suffix='.pl', delete=False, encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
            path = f.name
        p = subprocess.run([PERL, path], capture_output=True, text=True, env=env, encoding='utf-8')
        os.unlink(path)
        return p.stdout.splitlines(), p.stderr
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
        results = list(pool.map(run, chunks))
    got = [line for out, _ in results for line in out]
    err = ''.join(e for _, e in results)
    if err:
        print('perl stderr:', err[:2000])
    diffs = 0
    kinds = {}
    stats = {'a match': 0, 'two or more': 0, 'an empty match': 0, 'an undef group': 0, 'two groups set': 0}
    for _, _, _, _, want in cases:
        for s, (g, fg), _ in want:
            stats['a match'] += bool(fg)
            stats['two or more'] += len(fg) >= 2
            stats['an empty match'] += any(k == e for k, e, _ in fg)
            stats['an undef group'] += any(x is None for _, _, gs in fg for x in gs)
            stats['two groups set'] += any(sum(x is not None for x in gs) >= 2 for _, _, gs in fg)
    for want_line, got_line in zip(expect, got):
        k = want_line[0]
        kinds[k] = kinds.get(k, 0) + 1
        if want_line != got_line:
            diffs += 1
            if diffs <= 20:
                tag = want_line.split()[0][1:]
                ci, si = map(int, tag.split('.'))
                pattern, src, flags, groups, want = cases[ci]
                print(f'DIFF /{src}/{flags} on {rematch.lit(want[si][0])}\n  model {want_line}\n  perl  {got_line}')
    if len(got) != len(expect):
        print(f'line count: model {len(expect)}, perl {len(got)}')
        diffs += 1
    print('subjects with ' + ', '.join(f'{k}: {v}' for k, v in stats.items()))
    print(f'{len(cases)} patterns, {len(expect)} lines ({", ".join(f"{k} {v}" for k, v in sorted(kinds.items()))}), {diffs} differences')


if __name__ == '__main__':
    main()
