# places.py [N] [SEED]: writes.py's programs with the variable declared
# somewhere else than in a signature (D391: "a my, a parameter, a loop's
# variable, read in the sub it is declared in, or in the file's own
# statements for a file's"): a `my` of the sub, a `my` of an inner block of
# it, a `my` of the file's own statements (where `return 0` is `exit 0`), a
# `my` of a method, of an anonymous sub, and of an ADJUST.
import random, re, sys
import writes
from harness import table

inclass = lambda body: re.sub(r'\b(take2?|und)\(', r'main::\1(', body)

def placed(text, rng):
    head, rest = text.split('sub f(Maybe[Int] $m, Maybe[Int] $k, $c) {\n', 1)
    body, tail = rest.split('    return 0;\n}\n', 1)
    mine = '    my Maybe[Int] $m = $m0; my Maybe[Int] $k = $k0;\n'
    call = 'f(val($ARGV[0]), val($ARGV[1]), $ARGV[2] + 0);\n'
    assert call in tail
    kind = rng.randrange(6)
    if kind == 0:
        return head + 'sub f($m0, $k0, $c) {\n' + mine + body + '    return 0;\n}\n' + tail
    if kind == 1:
        return head + 'sub f($m0, $k0, $c) {\n    for my $once (1) {\n' + mine + body + '    }\n    return 0;\n}\n' + tail
    if kind == 2:
        body = re.sub(r'\breturn 0\b', 'exit 0', body)
        if 'return' in body: body = re.sub(r'\breturn ', 'exit 0 if ', body)
        return head + 'my $c = $ARGV[2] + 0;\nmy Maybe[Int] $m = val($ARGV[0]); my Maybe[Int] $k = val($ARGV[1]);\n' + body + 'say "end";\n'
    if kind == 3:
        return head.replace('use v5.42;\n', 'use v5.42;\nuse experimental "class";\n', 1) + 'class K {\n    method f($m0, $k0, $c) {\n' + mine + inclass(body) + '    return 0;\n    }\n}\n' + tail.replace(call, 'K->new->f(val($ARGV[0]), val($ARGV[1]), $ARGV[2] + 0);\n')
    if kind == 4:
        return head + 'my $f = sub ($m0, $k0, $c) {\n' + mine + body + '    return 0;\n};\n' + tail.replace(call, '$f->(val($ARGV[0]), val($ARGV[1]), $ARGV[2] + 0);\n')
    return head.replace('use v5.42;\n', 'use v5.42;\nuse experimental "class";\n', 1) + 'class K {\n    field $m0 :param; field $k0 :param; field $c :param;\n    ADJUST {\n' + mine + inclass(re.sub(r'\breturn 0\b', 'return', body)) + '    }\n}\n' + tail.replace(call, 'K->new(m0 => val($ARGV[0]), k0 => val($ARGV[1]), c => $ARGV[2] + 0);\n')

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 27)
    seen, progs = set(), []
    while len(progs) < n:
        p = placed(writes.program(rng), rng)
        if p not in seen: seen.add(p); progs.append((f'places|{len(progs)}', p))
    sys.exit(1 if table(progs, writes.ARGS) else 0)
