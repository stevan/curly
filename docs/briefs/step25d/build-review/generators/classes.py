# classes.py [N] [SEED]: writes.py's programs with the variable an object's.
# In one half `$m` is a Maybe[Shape] narrowed by `$m isa Square` (the read is
# `my Square $n = $m;` and `take(Square $x)`, the write another Shape's or
# undef); in the other by `defined $m` or `$m` alone (the read `my Shape $n =
# $m;`). A third of each has the variable a role's, Maybe[Named], narrowed by
# `$m does Loud`. Run as writes.py's are, twelve times each.
import random, re, sys
import writes
from harness import table

PRE = '''use v5.42;
use experimental "class";
role Named { method name; }
role Loud :does(Named) { method side; method shout() returns Str { return uc($self->name); } }
class Shape { method name() returns Str { return "shape"; } }
class Square :isa(Shape) :does(Loud) { method name() returns Str { return "square"; } method side() returns Int { return 2; } }
class Tiny :isa(Square) { method side() returns Int { return 1; } }
class Circle :isa(Shape) { method name() returns Str { return "circle"; } }
class Bell :does(Loud) { method name() returns Str { return "bell"; } method side() returns Int { return 8; } }
class Plain :does(Named) { method name() returns Str { return "plain"; } }
sub take(NARROW $x) returns Int { return SIDE; }
sub take2(NARROW $x, $y) returns Int { return SIDE; }
sub und() { return undef; }
sub val($s) { return $s eq "u" ? undef : $s eq "5" ? Square->new : $s eq "0" ? ZERO->new : OTHER->new; }
'''

def turned(text, rng):
    body = text[text.index('sub f('):]
    role = rng.random() < 0.34
    isa = rng.random() < 0.5
    wide = 'Named' if role else 'Shape'
    narrow = ('Loud' if role else 'Square') if isa else wide
    test = (lambda: '($m does Loud)') if isa and role else (lambda: '($m isa Square)') if isa else (lambda: rng.choice(['defined $m', '$m']))
    body = body.replace('Maybe[Int] $m, Maybe[Int] $k', f'Maybe[{wide}] $m, Maybe[{wide}] $k')
    body = re.sub(r'defined \$m\b|defined\(\$m\)', lambda m: test(), body)
    body = re.sub(r'my Int (\$n\d+) = \$m; say "r ", \$n\d+;', lambda m: f'my {narrow} {m[1]} = $m; say "r ", {m[1]}->name;', body)
    body = body.replace('my Maybe[Int] $m2', f'my Maybe[{wide}] $m2')
    body = body.replace('$m //= 5', '$m //= Square->new').replace('$m //= take(1)', '$m //= Tiny->new').replace('$m //= 2', '$m //= Square->new').replace('$m ||= 2', '$m ||= Square->new').replace('$m // 2', '$m // Square->new').replace('$k // 1', '$k // Square->new').replace('$k //= 2', '$k //= Square->new')
    pre = PRE.replace('NARROW', narrow).replace('SIDE', '$x->side' if isa else '1').replace('OTHER', 'Plain' if role else 'Circle').replace('ZERO', 'Bell' if role else 'Tiny')
    return pre + body

# No arithmetic on an object.
NUM = re.compile(r'\+\+|--|\+= 1|\$m \+ |\*\*=|/=|= take\(|\$m - |\$i = \$m')
writes.WS = [w for w in writes.WS if not NUM.search(w)]
writes.WE = [w for w in writes.WE if not NUM.search(w)]
writes.RX = [w for w in writes.RX if not NUM.search(w)]

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 26)
    seen, progs = set(), []
    while len(progs) < n:
        p = turned(writes.program(rng), rng)
        if p not in seen: seen.add(p); progs.append((f'classes|{len(progs)}', p))
    import os
    os.environ.setdefault('CURLY_PERL', os.environ.get('CURLY_PERL_ROLES', 'perl'))
    import harness
    harness.PERL = os.environ.get('CURLY_PERL_ROLES') or harness.PERL
    sys.exit(1 if table(progs, writes.ARGS) else 0)
