#!/usr/bin/env python3
"""t/9110 to t/9112: s/// (step 20c; D352 to D355). Built on
t/models/rematch.py's matcher, a matcher of its own by the definition, and
nothing of the compiler's or the runtime's; the substitution is written
here, by the definition:

  the matches it replaces: under /g the matches a list /g finds (from the
  end of the last, an empty match refused only where the last one was
  empty, rematch's `notempty`); without /g the first
  $& and $1 to $9 in the replacement: that match's, undef for a group
  that took no part
  the new string: the text between the matches kept, each match replaced
  the value: how many were replaced, or false for none; under /r the new
  string, and the subject as it was

Each case is a line of a program and the line it prints. In 9110 and
9111 the replacement is /e code that shows `$&` and each group, `u` for
undef, and the value is shown with `F` for false; in 9112 /r, and a
replacement in a string, only where every group of every match took part
(a group that took none is undef in the string, a fault, D352).

    python3 t/models/subst.py --program 9110 > t/9110-subst-model-global.pl
    python3 t/models/subst.py 9110 > t/9110-subst-model-global.expected
    python3 t/models/subst.py --program 9111 > t/9111-subst-model-once.pl
    python3 t/models/subst.py 9111 > t/9111-subst-model-once.expected
    python3 t/models/subst.py --program 9112 > t/9112-subst-model-copy.pl
    python3 t/models/subst.py 9112 > t/9112-subst-model-copy.expected
"""
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rematch


def matches(pattern, flags, s, glob):
    """Each match replaced, as (start, end, groups' strings or None)."""
    tree, groups = rematch.parse(pattern)
    search = rematch.matcher(tree, flags, s)
    found, at, notempty = [], 0, -1
    while True:
        got = search(at, notempty)
        if got is None:
            break
        k, e, caps = got
        found.append((k, e, [s[caps[n][0]:caps[n][1]] if n in caps else None for n in range(1, groups + 1)]))
        if not glob:
            break
        at, notempty = e, (e if k == e else -1)
    return groups, found


def replaced(s, found, repl):
    out, last = '', 0
    for k, e, gs in found:
        out += s[last:k] + repl(s[k:e], gs)
        last = e
    return out + s[last:]


def record(whole, gs):
    return '<' + whole + ''.join('|' + ('u' if g is None else g) for g in gs) + '>'


def code(groups):
    return ' . '.join(['"<"', '$&'] + [f'"|" . (defined(${n}) ? ${n} : "u")' for n in range(1, groups + 1)] + ['">"'])


HEAD = {
    9110: 'every match under /g, its groups and the count',
    9111: 'the first match alone, its groups and the count',
    9112: "/r's new string and the subject kept; a replacement in a string",
}


def build(test):
    r = random.Random(test)
    lines, out = [], []
    n = 0
    while n < 160:
        rematch.BUDGET[0] = 200000
        try:
            pattern = rematch.gen_pattern(r)
            # A backreference with a digit after it is two digits to perl,
            # octal or another group, which the language refuses (D226); and
            # the empty pattern is the last that matched (T66).
            if re.search(r'\\[1-9][0-9]', pattern) or pattern == '':
                continue
            s = ''.join(r.choice(rematch.ALPHA + ',;') for _ in range(r.randint(0, 9)))
            groups, found = matches(pattern, '', s, test != 9111)
            if groups > 9:
                continue
            if test in (9110, 9111):
                flags = 'ge' if test == 9110 else 'e'
                lines.append(f'$t = {rematch.lit(s)};')
                lines.append(f'$c = $t =~ s/{pattern}/{code(groups)}/{flags};')
                lines.append('say(($c ? $c : "F"), " ", $t);')
                out.append(f'{len(found) if found else "F"} {replaced(s, found, record)}')
            else:
                if r.random() < 0.5:
                    lines.append(f'$t = {rematch.lit(s)};')
                    lines.append(f'$u = $t =~ s/{pattern}/{code(groups)}/ger;')
                    lines.append('say "$u $t";')
                    out.append(f'{replaced(s, found, record)} {s}')
                else:
                    if any(g is None for _, _, gs in found for g in gs):
                        continue
                    text = '<$&' + ''.join(f'|${n}' for n in range(1, groups + 1)) + '>'
                    lines.append(f'$t = {rematch.lit(s)};')
                    lines.append(f'$c = $t =~ s/{pattern}/{text}/g;')
                    lines.append('say(($c ? $c : "F"), " ", $t);')
                    out.append(f'{len(found) if found else "F"} {replaced(s, found, record)}')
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
        print(f'# t/models/subst.py {test}: {HEAD[test]} (step 20c)')
        print('use v5.42;')
        print('use utf8;')
        print('use open ":std", ":encoding(UTF-8)";')
        print('my ($t, $c, $u);')
        print('\n'.join(lines))
    else:
        print('\n'.join(out))


if __name__ == '__main__':
    main(sys.argv[1:])
