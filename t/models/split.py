#!/usr/bin/env python3
"""t/8990 to t/8992: split (step 20b; D356, D357, D359). Built on
t/models/rematch.py's matcher, a matcher of its own by the definition, and
nothing of the compiler's or the runtime's; split's walk is written here,
by the definition:

  from where a field begins, the next match that ends past it: a match of
  no length is never where a field begins, and the matcher backtracks for
  a longer one there (rematch's `notempty`, the field's start every time)
  the field before the match, then what each group captured, undef for a
  group that took no part
  a limit above 0: at most that many fields; at 0 or none, no bound, and
  below 0 none either
  the field after the last match: kept when the string goes on past it,
  or when a limit was given and anything came before it
  with no limit, or 0: every trailing value that is the empty string or
  undef taken away, a field's or a group's
  awk's way (a string of one space): the blanks the string begins with
  skipped, then \\s+
  a pattern that is ^ and nothing more is ^ under /m
  where one value is wanted: how many values (only for a pattern with no
  group, the language refusing the rest, D359)
  assigned to a list of N scalars, with no limit: a limit of N + 1

Patterns are rematch's, which the language takes by construction.

    python3 t/models/split.py --program 8990 > t/8990-split-model-fields.pl
    python3 t/models/split.py 8990 > t/8990-split-model-fields.expected
    python3 t/models/split.py --program 8991 > t/8991-split-model-limits.pl
    python3 t/models/split.py 8991 > t/8991-split-model-limits.expected
    python3 t/models/split.py --program 8992 > t/8992-split-model-ways.pl
    python3 t/models/split.py 8992 > t/8992-split-model-ways.expected
"""
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rematch


def start_only(tree):
    kind = tree[0]
    if kind == 'assert':
        return tree[1] == '^'
    if kind == 'group' and tree[1] == 0:
        return start_only(tree[2])
    if kind in ('seq', 'alt') and len(tree[1]) == 1:
        return start_only(tree[1][0])
    return False


def split(pattern, flags, s, limit=None, awk=False):
    tree, groups = rematch.parse(pattern)
    if start_only(tree):
        flags += 'm'
    search = rematch.matcher(tree, flags, s)
    given = limit or 0
    left = given if given > 0 else None
    at = 0
    if awk:
        while at < len(s) and s[at] in rematch.SPACE:
            at += 1
    items = []
    while at < len(s):
        if left is not None:
            left -= 1
            if left == 0:
                break
        got = search(at, at)
        if got is None:
            break
        k, e, caps = got
        items.append(s[at:k])
        items += [s[caps[n][0]:caps[n][1]] if n in caps else None for n in range(1, groups + 1)]
        at = e
    if at < len(s) or (items and given != 0):
        items.append(s[at:])
    elif given == 0:
        while items and (items[-1] is None or items[-1] == ''):
            items.pop()
    return items, groups


def shown(items):
    return '|'.join('u' if v is None else f'[{v}]' for v in items)


JOIN = 'say join("|", map { defined($_) ? "[$_]" : "u" } '

HEAD = {
    8990: 'the fields and captures of patterns',
    8991: 'limits, counts, and a list of scalars assigned',
    8992: "awk's way, strings as patterns, ^ alone, the empty pattern",
}


def build(test):
    r = random.Random(test)
    lines, out = [], []
    n = 0
    while n < 160:
        rematch.BUDGET[0] = 200000
        try:
            if test == 8992:
                way = r.choice(['awk', 'awk', 'string', 'start', 'empty'])
                if way == 'awk':
                    s = ''.join(r.choice(' \nab\xa0') for _ in range(r.randint(0, 9)))
                    limit = r.choice([None, None, 1, 2, -1])
                    got, _ = split('\\s+', '', s, limit, awk=True)
                    src = "' '"
                elif way == 'string':
                    sep = r.choice([',', '::', '-', 'ab', '\t', '#', '}'])
                    s = ''.join(r.choice(['a', 'b', ',', ':', '-', '#', '}', '\t']) for _ in range(r.randint(0, 9)))
                    limit = r.choice([None, 2, -1])
                    pattern = ''.join(c if c.isalnum() else '\\x{%x}' % ord(c) for c in sep)
                    got, _ = split(pattern, '', s, limit)
                    src = rematch.lit(sep).replace('\t', '\\t')
                elif way == 'start':
                    s = ''.join(r.choice('ab\n') for _ in range(r.randint(0, 9)))
                    limit = r.choice([None, -1, 2])
                    src = r.choice(['/^/', '/(?:^)/', 'm{ ^ }x'])
                    got, _ = split('^', '', s, limit)
                else:
                    s = ''.join(r.choice(rematch.ALPHA) for _ in range(r.randint(0, 6)))
                    limit = r.choice([None, 2, -1])
                    src = '//'
                    got, _ = split('', '', s, limit)
                tail = '' if limit is None else f', {limit}'
                lines.append(f'{JOIN}split({src}, {rematch.lit(s)}{tail}));')
                out.append(shown(got))
                n += 1
                continue
            pattern = rematch.gen_pattern(r)
            # A backreference with a digit after it is two digits to perl,
            # octal or another group, which the language refuses (D226).
            if re.search(r'\\[1-9][0-9]', pattern):
                continue
            s = ''.join(r.choice(rematch.ALPHA + ',;') for _ in range(r.randint(0, 9)))
            if test == 8990:
                got, _ = split(pattern, '', s)
                lines.append(f'{JOIN}split(/{pattern}/, {rematch.lit(s)}));')
                out.append(shown(got))
            else:
                k = r.random()
                if k < 0.4:
                    limit = r.choice([0, 1, 2, 3, -1])
                    got, _ = split(pattern, '', s, limit)
                    lines.append(f'{JOIN}split(/{pattern}/, {rematch.lit(s)}, {limit}));')
                    out.append(shown(got))
                elif k < 0.7:
                    got, groups = split(pattern, '', s)
                    if groups:
                        continue
                    lines.append(f'$n = split /{pattern}/, {rematch.lit(s)};')
                    lines.append('say $n;')
                    out.append(str(len(got)))
                else:
                    width = r.randint(1, 3)
                    got, _ = split(pattern, '', s, width + 1)
                    names = ', '.join(f'$v{j}' for j in range(width))
                    lines.append(f'($v0, $v1, $v2) = (undef, undef, undef);')
                    lines.append(f'({names}) = split /{pattern}/, {rematch.lit(s)};')
                    lines.append(f'{JOIN}($v0, $v1, $v2));')
                    out.append(shown((got[:width] + [None, None, None])[:3]))
        except (rematch.TooLong, RecursionError):
            continue
        finally:
            rematch.BUDGET[0] = 10 ** 12
        n += 1
    return lines, out


def main(argv):
    program = argv[0] == '--program'
    test = int(argv[-1])
    lines, out = build(test)
    if program:
        print(f'# t/models/split.py {test}: {HEAD[test]} (step 20b)')
        print('use v5.42;')
        print('use utf8;')
        print('use open ":std", ":encoding(UTF-8)";')
        if test == 8991:
            print('my $n;')
            print('my ($v0, $v1, $v2);')
        print('\n'.join(lines))
    else:
        print('\n'.join(out))


if __name__ == '__main__':
    main(sys.argv[1:])
