#!/usr/bin/env python3
"""t/8890 to t/8893: transliteration (step 20a; D351, D358). A table of its
own, by the definition and nothing of the compiler's or the runtime's: a
`tr` is drawn as two lists of characters and ranges with its flags, both
written out as the program's text and kept as lists here, and what it does
to a string is worked out from the lists.

The definition it follows (D358, as perl 5.42 was found to do it):

  each character of the search list, by its place, becomes the character
  at that place in the replacement; past the replacement's end, its last
  character again, or under /d nothing, or, when the replacement is
  empty and there is no /d, the character itself; a character given
  twice takes its first place
  /c           the table takes every character the search list does not
               hold, and makes each the replacement's one character, or
               deletes it under /d, or leaves it
  /s           a run of one character the table made is one character; a
               character the table deleted does not end the run, and one
               the table did not take does
  /r           the new string, the subject left as it was
  the count    how many characters of the string the table took

Only what the language takes is drawn: no replacement longer than the
search list, no /d with a replacement as long, under /c a replacement of
at most one character and none with /d, no table that makes a character
below U+0100 one past U+00FF, no written replacement that makes every
character itself, a range only upward (D358). A string holds characters
the lists name and characters they don't, past ASCII too in 8893.

    python3 t/models/trans.py --program 8890 > t/8890-tr-model-lists.pl
    python3 t/models/trans.py 8890 > t/8890-tr-model-lists.expected
    python3 t/models/trans.py --program 8891 > t/8891-tr-model-flags.pl
    python3 t/models/trans.py 8891 > t/8891-tr-model-flags.expected
    python3 t/models/trans.py --program 8892 > t/8892-tr-model-copies.pl
    python3 t/models/trans.py 8892 > t/8892-tr-model-copies.expected
    python3 t/models/trans.py --program 8893 > t/8893-tr-model-wide.pl
    python3 t/models/trans.py 8893 > t/8893-tr-model-wide.expected
"""
import random
import sys

ASCII = [chr(c) for c in range(0x20, 0x7f)]
WIDE = ['é', 'ß', 'ÿ', 'Ā', 'α', 'ω', 'Ж', '中', '😀', '🙂']


def text(c):
    """A character as a list writes it."""
    n = ord(c)
    if c in '/\\-$@':
        return '\\' + c
    if 0x20 <= n < 0x7f:
        return c
    return '\\x{%X}' % n


def quoted(s):
    """A string as a double-quoted literal writes it."""
    out = ''
    for c in s:
        if c in '"\\$@':
            out += '\\' + c
        else:
            out += c
    return '"' + out + '"'


def expand(items):
    out = []
    for lo, hi in items:
        out.extend(chr(c) for c in range(ord(lo), ord(hi) + 1))
    return out


def written(items):
    return ''.join(text(lo) if lo == hi else text(lo) + '-' + text(hi) for lo, hi in items)


def table(search, repl, c, d):
    """What each character the table takes becomes: a character, '' for
    deleted, None for itself; and for /c, what the rest become."""
    S, R = expand(search), expand(repl)
    if c:
        held = set(S)
        rest = R[0] if R else ('' if d else None)
        return held, rest
    m = {}
    for k, ch in enumerate(S):
        if ch in m:
            continue
        if k < len(R):
            m[ch] = R[k]
        elif d:
            m[ch] = ''
        elif not R:
            m[ch] = None
        else:
            m[ch] = R[-1]
    return m, None


def apply(s, search, repl, c, d, sq):
    m, rest = table(search, repl, c, d)
    out = []
    count = 0
    last = None
    for ch in s:
        took = (ch not in m) if c else (ch in m)
        if not took:
            out.append(ch)
            last = None
            continue
        count += 1
        to = rest if c else m[ch]
        if to == '':
            continue
        now = ch if to is None else to
        if sq and now == last:
            continue
        last = now
        out.append(now)
    return ''.join(out), count


def taken(search, repl, c, d, s_flag):
    """Whether the language takes this tr (D358)."""
    S, R = expand(search), expand(repl)
    if c:
        return len(R) <= 1 and not (d and R)
    if len(R) > len(S):
        return False
    if d and R and len(R) == len(S):
        return False
    m, _ = table(search, repl, c, d)
    for ch, to in m.items():
        if to and ord(ch) <= 0xff and ord(to) > 0xff:
            return False
    if R and not d and not s_flag and all(to == ch for ch, to in m.items()):
        return False
    return True


# Characters a list does not draw: t/checks.py's reader of a test, which
# looks for a hash shown in its order, takes a quote in a list for the
# start of a string and `%` for a hash. A subject may hold them.
UNLISTED = set('\'"#%')


def draw_list(rng, alphabet, most):
    alphabet = [c for c in alphabet if c not in UNLISTED]
    items = []
    for _ in range(rng.randint(0, most)):
        a = rng.choice(alphabet)
        if rng.random() < 0.3:
            b = rng.choice(alphabet)
            lo, hi = min(a, b, key=ord), max(a, b, key=ord)
            if ord(hi) - ord(lo) <= 40:
                items.append((lo, hi))
                continue
        items.append((a, a))
    return items


HEAD = {
    8890: 'lists and ranges, no flags',
    8891: 'the flags c, d and s',
    8892: 'copies (/r) and counts of values',
    8893: 'characters past ASCII',
}


def build(test):
    rng = random.Random(test)
    alphabet = ASCII[:] if test != 8893 else ASCII[33:60] + WIDE
    small = ['a', 'b', 'c', 'd', 'e', 'x', 'y', '-', '.', ' ', '1', '2'] if test != 8893 else ['a', 'b', 'é', 'Ā', 'α', 'ω', '😀', '-', ' ']
    lines = ['my $s;', 'my $t;', 'my $n;']
    out = []
    made = 0
    while made < 120:
        pool = small if rng.random() < 0.6 else alphabet
        search = draw_list(rng, pool, 4)
        repl = draw_list(rng, pool, 3)
        flags = ''
        if test == 8891:
            flags = ''.join(f for f in 'cds' if rng.random() < 0.4)
        if test == 8892:
            flags = 'r' if rng.random() < 0.6 else ''
            if rng.random() < 0.4:
                repl = []
        if test == 8893 and rng.random() < 0.3:
            flags = ''.join(f for f in 'cds' if rng.random() < 0.3)
        c, d, s_flag, r = 'c' in flags, 'd' in flags, 's' in flags, 'r' in flags
        if not taken(search, repl, c, d, s_flag):
            continue
        subject = ''.join(rng.choice(pool + [x for x in expand(search)][:6]) for _ in range(rng.randint(0, 9)))
        new, count = apply(subject, search, repl, c, d, s_flag)
        tr = f'tr/{written(search)}/{written(repl)}/{flags}'
        counting = not repl and not d and not s_flag and not r
        if r:
            lines.append(f'$s = {quoted(subject)}; $t = $s =~ {tr}; say "[$t][$s]";')
            out.append(f'[{new}][{subject}]')
        elif counting:
            lines.append(f'$s = {quoted(subject)}; $n = ($s =~ {tr}); say "$n [$s]";')
            out.append(f'{count} [{subject}]')
        else:
            lines.append(f'$s = {quoted(subject)}; $n = ($s =~ {tr}); say "$n [$s]";')
            out.append(f'{count} [{new}]')
        made += 1
    return lines, out


def main(argv):
    program = argv[0] == '--program'
    test = int(argv[-1])
    lines, out = build(test)
    if program:
        print(f'# t/models/trans.py {test}: {HEAD[test]} (step 20a)')
        print('use v5.42;')
        print('use utf8;')
        print('use open ":std", ":encoding(UTF-8)";')
        print('\n'.join(lines))
    else:
        print('\n'.join(out))


if __name__ == '__main__':
    main(sys.argv[1:])
