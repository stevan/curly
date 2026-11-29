# Turns grey-static's numeric Test::More scripts into the body of a program
# for the language, each change mechanical and counted: the tests of
# examples/grey-tensor.pl, grey-vector.pl and grey-matrix.pl (BENDS.md,
# "grey-static's numeric classes").
#
#     python3 docs/briefs/grey-numeric-tests.py GREY_STATIC/t/grey/static/05-datatypes OUT 000-tensor,010-core
#
# The program round it is the classes, as the examples have them, and the
# examples' Test::More; perl's run of the whole is the expected output.
import re
import sys
import glob

T = sys.argv[1].rstrip('/') + '/'
counts = {}


def count(k, n=1):
    counts[k] = counts.get(k, 0) + n


def block_end(s, j):
    o, c = s[j], {'(': ')', '{': '}', '[': ']'}[s[j]]
    d = 0
    for k in range(j, len(s)):
        if s[k] == o:
            d += 1
        elif s[k] == c:
            d -= 1
            if d == 0:
                return k + 1
    raise Exception('unclosed at %d' % j)


def rewrite_args(s):
    out, pos = '', 0
    pat = re.compile(r'sub\s*\{')
    while True:
        m = pat.search(s, pos)
        if not m:
            return out + s[pos:]
        j = m.end() - 1
        k = block_end(s, j)
        inner = rewrite_args(s[j + 1:k - 1])
        own = re.sub(r'sub \(@arg\) \{', '', inner)
        if '$_[' in re.sub(r'sub\s*(\(@arg\))?\s*\{[^{}]*\}', '', inner):
            inner = inner.replace('$_[', '$arg[')
            out += s[pos:m.start()] + 'sub (@arg) {' + inner + '}'
            count('$_[N] in a sub, a signature')
        else:
            out += s[pos:m.start()] + s[m.start():j + 1] + inner + '}'
        pos = k


# Subtests that use the overloaded operators without saying so, found by
# their bodies: an operator between two variables that hold objects.
USES_OPERATORS = {
    'math operations - 2D tensors', 'math operations - 3D tensors', 'math operations - with floating point numbers',
    'comparison operations - 2D tensors', 'comparison operations - with floating point numbers', 'comparison operations - with negative numbers',
    'logical operations - 2D tensors', 'logical operations - with negative numbers', 'combining logical operations',
    'logical operations with comparison results', 'combined reductions and operations',
    # found by running the converted program under perl, where each dies
    # with an object's address for a class's name: an operator with a literal
    'chained operations', 'reductions after operations', 'reductions with mixed operations',
}


def convert(path):
    s = open(path).read().split('\n__END__')[0]
    s = re.sub(r'^#!.*\n', '', s, flags=re.M)
    s = re.sub(r'^\s*use .*?;[ \t]*\n', '', s, flags=re.M)
    s = re.sub(r'^\s*done_testing;\s*\n', '', s, flags=re.M)
    # subtest 'NAME' => sub { ... };  ->  subtest('NAME', sub { ... });
    out, pos = '', 0
    pat = re.compile(r"subtest\s+('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")\s*=>\s*sub\s*\{")
    while True:
        m = pat.search(s, pos)
        if not m:
            out += s[pos:]
            break
        j = m.end() - 1
        k = block_end(s, j)
        name = m.group(1)
        inner = s[j:k]
        rest = s[k:]
        semi = re.match(r'\s*;', rest)
        assert semi, (path, name)
        if re.search(r'overload|operator', name, re.I) or name.strip("'") in USES_OPERATORS:
            count('subtests of the overloaded operators, left out')
            out += s[pos:m.start()] + f'# left out: {name}, of an overloaded operator (overloading is cut)'
            pos = k + semi.end()
            continue
        count('subtests')
        out += s[pos:m.start()] + f'subtest({name}, sub ' + inner + ');'
        pos = k + semi.end()
    s = out
    # throws_ok { CODE } qr/RE/, 'NAME';  dies_ok { CODE } 'NAME';  lives_ok
    for word in ['throws_ok', 'dies_ok', 'lives_ok']:
        out, pos = '', 0
        while True:
            i = s.find(word + ' {', pos)
            if i < 0:
                out += s[pos:]
                break
            j = s.index('{', i)
            k = block_end(s, j)
            rest = s[k:]
            m = re.match(r"\s*(?:qr/(?:[^/\\]|\\.)*/\s*,\s*)?(.*?)\s*;", rest, re.S)
            assert m, (path, word)
            out += s[pos:i] + f'{word}(sub {s[j:k]}, {m.group(1)});'
            pos = k + m.end()
            count(word)
        s = out
    # like($x, qr/RE/, 'NAME')  ->  like($x, 'NAME')
    s, n = re.subn(r"like\((.*?),\s*qr/(?:[^/\\]|\\.)*/\s*,", r"like(\1,", s)
    count('like', n)
    # sub { ... $_[N] ... }  ->  sub (@arg) { ... $arg[N] ... }  (D17): the
    # innermost subs first, each seeing only its own body
    s = rewrite_args(s)
    # isa_ok($x, Scalar::)  ->  isa_ok($x, 'Scalar')
    s, n = re.subn(r"\b([A-Z]\w*)::(\s*[,)])", r"'\1'\2", s)
    count("NAME:: as a string", n)
    return s


def main(dirs, out):
    files = sorted(f for d in dirs for f in glob.glob(T + d + '/*.t'))
    parts = []
    for f in files:
        rel = f[len(T):]
        if rel == '010-core/001-scalar.t':
            count('files left out: 010-core/001-scalar.t, all overloaded operators of Scalar')
            continue
        parts.append(f'say "# {rel}";\n{{\n' + convert(f).strip('\n') + '\n}\n')
        count('files')
    open(out, 'w').write('\n'.join(parts))
    for k, v in counts.items():
        print(f'{k}: {v}')


main(sys.argv[3].split(','), sys.argv[2])
