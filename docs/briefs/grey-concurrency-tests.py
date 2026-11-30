# Turns grey-static's concurrency Test::More scripts into the body of a
# program for the language, each change mechanical and counted: the tests
# of examples/grey-executor.pl, grey-flow.pl and grey-flow-more.pl
# (BENDS.md, "grey-static's concurrency").
#
#     python3 docs/briefs/grey-concurrency-tests.py GREY_STATIC/t/grey/static/04-concurrency OUT 003,006,007
#
# The last argument is the files' numbers. Built on
# docs/briefs/grey-numeric-tests.py's conversions, with what these tests
# use besides: eq_or_diff, eval { } and $@, @$ and %$, and the subtests
# that read the real clock through Time::HiRes, left out.
import re
import sys
import glob
import importlib.util

import os
spec = importlib.util.spec_from_file_location('numeric', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grey-numeric-tests.py'))
sys_argv = sys.argv
sys.argv = ['x', '/nonexistent/', '/dev/null', 'none']
numeric = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(numeric)
except SystemExit:
    pass
sys.argv = sys_argv
counts = numeric.counts
counts.clear()
count = numeric.count
block_end = numeric.block_end

T = sys.argv[1].rstrip('/') + '/'


def drop_subtests(s, test, why='which reads the real clock (Time::HiRes)', key='subtests that read the real clock, left out'):
    out, pos = '', 0
    pat = re.compile(r"subtest\(('(?:[^'\\]|\\.)*'), sub \{")
    while True:
        m = pat.search(s, pos)
        if not m:
            return out + s[pos:]
        j = m.end() - 1
        k = block_end(s, j)
        rest = re.match(r'\);', s[k:])
        assert rest, m.group(1)
        if test(m.group(1), s[j:k]):
            out += s[pos:m.start()] + f'# left out: {m.group(1)}, {why}'
            count(key)
        else:
            out += s[pos:k + rest.end()]
        pos = k + rest.end()


HOISTED = []
# Subtests that catch, with try or eval, what is a fault here (a required
# parameter not given to new, D178), found by running the program.
CATCHES_A_FAULT = {
    'promise requires executor',
}


def hoist_packages(s):
    # package NAME { use ...; class NAME ... { } }: the class, lifted to the
    # top of the program, where a class stands (step 17a); package is step 18
    out, pos = '', 0
    while True:
        m = re.compile(r'package\s+([\w:]+)\s*\{').search(s, pos)
        if not m:
            return out + s[pos:]
        j = m.end() - 1
        k = block_end(s, j)
        inner = s[j + 1:k - 1]
        c = re.search(r'class\s+' + re.escape(m.group(1)) + r'\b[^{]*\{', inner)
        assert c, m.group(1)
        ck = block_end(inner, c.end() - 1)
        assert inner[:c.start()].strip() == '' and inner[ck:].strip() == '', m.group(1)
        cls = inner[c.start():ck]
        cls = re.sub(r'\n' + ' ' * (len(inner[:c.start()]) - len(inner[:c.start()].lstrip(' ')) if False else 0), '\n', cls)
        HOISTED.append('# bend: package ' + m.group(1) + ' { class ' + m.group(1) + ' ... }, in a test, at the top\n# (package, step 18; a class stands at the top level, step 17a)\n' + cls)
        out += s[pos:m.start()] + f'# (class {m.group(1)} is at the top of the program)'
        pos = k
        count('classes in a package in a test, lifted to the top')


def convert(path):
    s = numeric.convert(path)
    s = hoist_packages(s)
    if path.endswith('003-executor.t'):
        # Named subs at the file's top level, which call each other: the file
        # is a block here, so they are code references in a my declared first
        # (a named sub stands at the top level, step 8).
        for old, new in [('sub ping ($n) {', '# bend: sub ping and sub pong, each a code reference in a my\nmy ($ping, $pong);\n$ping = sub ($n) {'),
                         ('sub pong ($n) {', '$pong = sub ($n) {'),
                         ('$exe2->next_tick(pong($n - 1)) if $n;\n    }\n}', '$exe2->next_tick($pong->($n - 1)) if $n;\n    }\n};'),
                         ('$exe1->next_tick(ping($n - 1)) if $n;\n    }\n}', '$exe1->next_tick($ping->($n - 1)) if $n;\n    }\n};'),
                         ('$exe1->next_tick(ping(10));', '$exe1->next_tick($ping->(10));')]:
            assert s.count(old) == 1, old
            s = s.replace(old, new)
        count('named subs in a test file, code references')
    s = drop_subtests(s, lambda name, body: 'Time::HiRes' in body)
    s = drop_subtests(s, lambda name, body: name.strip("'") in CATCHES_A_FAULT, 'which catches what the language faults on, and a fault is not caught (D13)', 'subtests that catch a fault, left out')
    # sub ($a, $b) { ... }: the parameters renamed in the sub (D55)
    out, pos = '', 0
    while True:
        m = re.compile(r'sub\s*\(\$a,\s*\$b\)\s*\{').search(s, pos)
        if not m:
            out += s[pos:]
            break
        j = m.end() - 1
        k = block_end(s, j)
        b = re.sub(r'\$a\b', '$x1', s[j:k])
        b = re.sub(r'\$b\b', '$x2', b)
        out += s[pos:m.start()] + 'sub ($x1, $x2) ' + b
        pos = k
        count('sub ($a, $b), renamed (D55)')
    s = out
    s, n = re.subn(r'map \{ ([^{}]*?=>[^{}]*?) \}', r'map { (\1) }', s)
    count('a comma in the block of a map, the list in brackets (D113)', n)
    # the tests' own bend: a hash copied whole into a new one, { $o->%*, ... },
    # its pairs sorted for the oracle's reading rule (t/checks.py)
    s, n = re.subn(r'\{ %\$o, ', '{ (map { ($_ => $o->{$_}) } sort keys %$o), ', s)
    count("a hash copied whole, its pairs sorted for the oracle's reading rule", n)
    s, n = re.subn(r'\beq_or_diff\(', 'is_deeply(', s)
    s, n = re.subn(r'(\)\s*\{\s*)\{(\s*\w+\s*=>)', r'\1+{\2', s)
    count('a block that begins as a hash, +{ } (D113)', n)
    count('eq_or_diff, is_deeply', n)
    # eval { BODY };  ->  $evalerr = ''; try { BODY } catch ($e) { $evalerr = $e }
    out, pos = '', 0
    while True:
        m = re.compile(r'\beval\s*\{').search(s, pos)
        if not m:
            out += s[pos:]
            break
        j = m.end() - 1
        k = block_end(s, j)
        semi = re.match(r'\s*;', s[k:])
        assert semi, path
        out += s[pos:m.start()] + "$evalerr = ''; try " + s[j:k] + ' catch ($e) { $evalerr = $e }'
        pos = k + semi.end()
        count('eval { } and $@, try (D20)')
    s = out.replace('$@', '$evalerr')
    s, n1 = re.subn(r'@\$(\w+)', r'$\1->@*', s)
    s, n2 = re.subn(r'%\$(\w+)', r'$\1->%*', s)
    count('@$ and %$, the arrow (D108)', n1 + n2)
    return s


files = sorted(f for f in glob.glob(T + '0*.t') if f[len(T):len(T) + 3] in sys.argv[3].split(','))
parts = []
for f in files:
    rel = f[len(T):]
    parts.append(f'say "# {rel}";\n{{\n' + convert(f).strip('\n') + '\n}\n')
    count('files')
open(sys.argv[2], 'w').write('\n\n'.join(HOISTED) + '\n\n' + '\n'.join(parts))
for k, v in counts.items():
    print(f'{k}: {v}')
