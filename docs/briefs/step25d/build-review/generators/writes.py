# writes.py [N] [SEED]: a test, a region, a write of the variable and a read
# of it where only a narrowed read compiles (`my Int $n{(u := next(uid))} = $m;`, `take($m)`),
# each drawn from its list, the whole put in a loop or not. Each program that
# compiles is run twelve times ($m undef, 5, 0; $k undef, 7; $c 0, 1) under
# perl and under the build with the knob (harness.py). A narrowing that
# outlived a write, or a test that did not hold, is INTERNAL.
import random, re, sys
from harness import table

HEAD = '''use v5.42;
sub take(Int $x) returns Int { return $x; }
sub take2(Int $x, $y) returns Int { return $x; }
sub und() { return undef; }
sub val($s) { return $s eq "u" ? undef : $s + 0; }
sub f(Maybe[Int] $m, Maybe[Int] $k, $c) {
    my $i = 0;
    my $t = 0;
%s
    return 0;
}
f(val($ARGV[0]), val($ARGV[1]), $ARGV[2] + 0);
say "end";
'''
ARGS = [(m, k, c) for m in ('u', '5', '0') for k in ('u', '7') for c in ('0', '1')]

# Tests: (text, the same negated). Some say `$m` is defined when true, some
# only look as if they did, some write it.
POS = [
    'defined $m', 'defined($m)', '!!defined $m', '!(!defined $m)', 'not !defined $m', '(not not defined $m)',
    'defined $m && $c', '$c && defined $m', 'defined $m && defined $k', 'defined $k && defined $m',
    '!(!defined $m || $c)', '!(!defined $m || !defined $k)', '!($c || !defined $m)',
    '(defined $m and $c)', '(defined $m and not $c)', '!(not defined $m or $c)',
    'defined($m = $k)', 'defined($m = $k) && $c', '$c && defined($m = $k)', '!(!defined($m = $k))',
    'defined $m && defined($k = $m)', 'defined($k = $m)',
    # what only looks like one
    'defined $m || $c', '$c || defined $m', '!(defined $m && $c)', '!defined $m', 'defined $k',
    '(defined $m) == 1', 'defined($m // $k)', 'defined($m && $k)', '(defined $m xor $c)', '(defined $m ? 1 : 0)',
    '!(!defined $m && !$c)', '!(!defined $m && !defined $k)', 'defined $m || defined $k',
    # a write in the test
    'defined $m && !defined($m = und())', 'defined $m && !defined($m = $k)', 'defined $m && (($m = $k) // 1)',
    'defined($m = $k) && !defined($m = und())', 'defined($m = ($m = und()))', 'defined($m = $k) || defined($m = und())',
    '!defined($m = und()) && defined $m', 'defined $m && $t++ < 9 && !defined($m = $k)', 'defined($m //= $k)',
    'defined($m = $k) && ($m = $k) // 1', '(defined $m && $c) && !defined($m = und())', 'defined $m && ($c || !defined($m = und()))',
    '!(!defined $m || defined($m = und()))', '!(!defined $m || !defined($m = $k) || $c)', 'defined $m && defined $k && !defined($m = und())',
    'defined($k = $m = und()) || defined $m', 'defined $m && ++$m && !defined($m = und())',
    
]
neg = lambda t: '!(%s)' % t

# Writes, as statements and as expressions.
WS = [
    '$m = und();', '$m = $k;', 'undef $m;', '($m) = ();', '($k, $m) = (1);', '($m, $k) = ($k, $m);',
    'my ($y1, $y2) = ($m = und(), 1);', '$k = $m = und();', '$m //= $k;', '$m ||= $k;', '$m &&= $k;', '$m = und() if $c;',
    '$m = und() unless $c;', '$m = und() for (1);', '$m = und() while $t++ < 1;', 'take2(1, $m = und());', 'my @r1 = map { $m = und(); 1 } 1;',
    'my @r1 = grep { undef $m; 1 } 1;', 'my @r1 = sort { $m = und(); $a <=> $b } 2, 1;', 'try { $m = und(); } catch ($e) { }',
    'try { die "x\\n"; } catch ($e) { $m = und(); }', '{ $m = und(); }', 'if ($c) { $m = und(); }', 'if ($c) { } else { $m = und(); }',
    'if ($c) { } elsif (!defined($m = und())) { }', 'while (!defined($m = und())) { last; }', 'until (defined($m = und())) { last; }',
    'for (my $j = 0; $j < 1; $m = und()) { $j++; }', 'for ($m = und(); $t < 0; ) { }', 'for (; !defined($m = $k) && $t++ < 1; ) { }',
    'for my $j (1) { $m = und(); }', 'for my $j ($m = und(), 1) { }', 'do { $m = und(); } while ($t++ < 0);', 'do { } until (!defined($m = und()));',
    'my $g1 = sub { $m = und(); }; $g1->();', 'my $s1 = "x" . (defined($m = und()) ? 1 : 2);', 'say "w" if !defined($m = und());',
    'my $y3 = $c ? 1 : ($m = und());', 'my $y4 = $c && ($m = und());', 'my @y5 = (1, $m = und());', 'my %y6 = (a => ($m = und()));',
    'my $y7 = [$m = und()];', 'return 0 if !defined($m = $k);', '$m++;', '$m--;', '++$m;', '$m += 1;', '$m = $m + 1;', '$m = take($m);', '$m = $c ? $m : undef;',
    '$m = (($m = und()) // 3);', '$m += (($m = und()) // 3);', '$m //= ($m = und());', '$m = und(); $m = 4;', '($m, $k) = (undef, 1) if $c;',
    'my Maybe[Int] $m2 = ($m = und());', '$i = ($m = und()) // 0;', '$t += defined($m = und()) ? 1 : 0;', '$m **= 0.5;', '$m /= 2;',
]
WE = ['($m = und())', '($m = $k)', '($k = $m = und())', '($m //= $k)', '($m &&= $k)', '($m ||= $k)', '$m++', '--$m', '($m += 1)',
      '($c ? ($m = und()) : 1)', '($c && ($m = und()))', '(defined($m = und()) ? 1 : 0)', '(sub { $m = und(); 1 })->()', '(map { $m = und(); 1 } 1)[0]']
# A read that compiles only narrowed, alone and in one statement with a write.
R = 'my Int $n%d = $m; say "r ", $n%d;'
def reads(rng, n):
    return R % (n, n)
RX = ['take($m)', 'take($m) + (%s // 0)', '(%s // 0) + take($m)', 'take2($m, %s)', '((%s) // 0) * 0 + take($m)', '($c ? $m : (%s // 0))',
      '($c ? (%s // 0) : $m)', '((%s) // $m)', '($m + ((%s) // 0))', 'take(take2($m, %s))', '(take($m), %s)[0]', '$m - (!defined(%s) ? 1 : 0)']

def named(w, uid):
    u = next(uid)
    return re.sub(r'([$@%])(y\d|r1|g1|s1|m2)\b', lambda m: f'{m[1]}{m[2]}_{u}', w)

def block(rng, uid):
    """Statements with a read and, usually, a write, in some order and depth."""
    w = named(rng.choice(WS), uid); r = lambda: reads(rng, next(uid)); we = rng.choice(WE)
    if rng.random() < 0.25: return r()   # no write at all: what a test alone says
    forms = [
        lambda: r(), lambda: f'{w} {r()}', lambda: f'{r()} {w}', lambda: f'{r()} {w} {r()}',
        lambda: f'if ($c) {{ {w} }} {r()}', lambda: f'{{ {w} }} {r()}', lambda: f'for my $j (1, 2) {{ {r()} {w} }}',
        lambda: f'while ($t++ < 2) {{ {r()} {w} }}', lambda: f'for (my $j = 0; $j < 2; $j++) {{ {r()} {w} }}',
        lambda: f'do {{ {r()} {w} }} while ($t++ < 2);', lambda: f'for my $j (1, 2) {{ if ($j == 2) {{ {r()} }} else {{ {w} }} }}',
        lambda: f'my @q{next(uid)} = map {{ my $v = take($m) + ({we} // 0); $v }} 1, 2; ', lambda: f'my @q{next(uid)} = map {{ take($m) }} (1, {we} // 2); ',
        lambda: f'my @q{next(uid)} = grep {{ my $v = take($m); {we}; 1 }} 1, 2; ', lambda: f'my @q{next(uid)} = sort {{ take($m) + (({we}) // 0) * 0 + $a <=> $b }} 2, 1, 3; ',
        lambda: f'my $h{(u := next(uid))} = sub {{ {r()} }}; {w} $h{u}->();', lambda: f'try {{ {w} die "x\\n" if $c; }} catch ($e) {{ {r()} }}',
        lambda: f'try {{ {r()} }} catch ($e) {{ }} {w} try {{ {r()} }} catch ($e) {{ }}', lambda: f'my $x{(u := next(uid))} = {rng.choice(RX[1:]) % we}; say "x ", $x{u} // "u";',
        lambda: f'say "x ", {rng.choice(RX[1:]) % we} // "u";', lambda: f'if ($c) {{ {r()} }} else {{ {w} }} {r()}', lambda: f'if ({rng.choice(WE)} // 1) {{ {r()} }}',
        lambda: f'if ($c) {{ }} elsif (!defined({we})) {{ }} else {{ {r()} }} ', lambda: f'unless ($c) {{ {w} }} {r()}', lambda: f'say "x ", take($m) for (1, 2); {w} {r()}',
        lambda: f'my Int $n{(u := next(uid))} = $m + (({we}) // 0); say "r ", $n{u};', lambda: f'my Int $n{(u := next(uid))} = (({we}) // 0) + $m; say "r ", $n{u};',
        lambda: f'my Int $n{(u := next(uid))} = ($m, {we})[0]; say "r ", $n{u};', lambda: f'my Int $n{(u := next(uid))} = $c ? $m : (({we}) // $m); say "r ", $n{u};',
        lambda: f'my ($n{(u := next(uid))}, $o{u}) = ($m, {we}); my Int $p{u} = $n{u} // 0; say "r ", $p{u}; {r()}', lambda: f'$i = $m while $t++ < 2 && defined({we}); {r()}',
    ]
    return rng.choice(forms)()

def one(rng, uid):
    """A single statement or expression with a read, for the regions that are one."""
    we = rng.choice(WE)
    return rng.choice(RX) % we if '%s' in (x := rng.choice(RX)) else x

def region(rng, T, uid):
    S = lambda: block(rng, uid)
    X = lambda: (lambda x: x % rng.choice(WE) if '%s' in x else x)(RX[0] if rng.random() < 0.3 else rng.choice(RX))
    N = neg(T)
    forms = [
        lambda: f'if ({T}) {{ {S()} }}', lambda: f'if ({N}) {{ say "no"; }} else {{ {S()} }}', lambda: f'unless ({N}) {{ {S()} }}',
        lambda: f'if ($c) {{ say "c"; }} elsif ({T}) {{ {S()} }}', lambda: f'if ({N}) {{ say "no"; }} elsif ($c) {{ {S()} }} else {{ {S()} }}',
        lambda: f'if ({N}) {{ }} elsif ({rng.choice(WE)} // 1) {{ {S()} }} else {{ {S()} }}', lambda: f'if ({N}) {{ }} elsif ($c) {{ }} elsif ($t) {{ }} else {{ {S()} }}',
        lambda: f'while ({T}) {{ {S()} last if $i++ > 1; }}', lambda: f'until ({N}) {{ {S()} last if $i++ > 1; }}',
        lambda: f'while ({T}) {{ last if $i++ > 1; {S()} }}', lambda: f'while ({T}) {{ if ($i++ > 1) {{ last; }} {S()} next if $c; {S()} }}',
        lambda: f'say "x ", {X()} // "u" if {T};', lambda: f'say "x ", {X()} // "u" unless {N};', lambda: f'$i = {X()} // 0 while {T} && $t++ < 2;',
        lambda: f'$i = {X()} // 0 until {N} || $t++ > 1;', lambda: f'my $x{(u := next(uid))} = {T} ? {X()} : 0; say "x ", $x{u} // "u";', lambda: f'my $x{(u := next(uid))} = {N} ? 0 : {X()}; say "x ", $x{u} // "u";',
        lambda: f'my $x{(u := next(uid))} = {T} && {X()}; say "x ", $x{u} // "u";', lambda: f'my $x{(u := next(uid))} = {N} || {X()}; say "x ", $x{u} // "u";',
        lambda: f'my $x{(u := next(uid))} = ({T} and {X()}); say "x ", $x{u} // "u";', lambda: f'my $x{(u := next(uid))} = ({N} or {X()}); say "x ", $x{u} // "u";',
        lambda: f'my $x{(u := next(uid))} = {T} ? ({T} ? {X()} : 1) + {X()} : 0; say "x ", $x{u} // "u";', lambda: f'my $x{(u := next(uid))} = {N} ? 0 : $c ? {X()} : {X()}; say "x ", $x{u} // "u";',
        lambda: f'return 0 unless {T}; {S()}', lambda: f'return 0 if {N}; {S()}', lambda: f'{T} or return 0; {S()}', lambda: f'{N} and return 0; {S()}',
        lambda: f'{T} or die "d\\n"; {S()}', lambda: f'{N} and die "d\\n"; {S()}', lambda: f'die "d\\n" unless {T}; {S()}', lambda: f'exit 3 if {N}; {S()}',
        lambda: f'if ({N}) {{ say "g"; return 0; }} {S()}', lambda: f'unless ({T}) {{ say "g"; return 0; }} {S()}', lambda: f'if ({N}) {{ {named(rng.choice(WS), uid)} return 0; }} {S()}',
        lambda: f'for my $j (1, 2) {{ next unless {T}; {S()} }}', lambda: f'for my $j (1, 2) {{ last if {N}; {S()} }}', lambda: f'for my $j (1, 2) {{ if ({N}) {{ next; }} {S()} }}',
        lambda: f'while ($i++ < 2) {{ {T} or next; {S()} }}', lambda: f'for my $j (1, 2) {{ {S()} next unless {T}; {S()} }}',
        lambda: f'if ({N}) {{ if ($c) {{ return 0; }} }} {S()}', lambda: f'if ({N}) {{ return 0 if $c; }} {S()}', lambda: f'if ({N}) {{ return 0; }} else {{ }} {S()}',
        lambda: f'if ({N}) {{ return 0; say "never"; }} {S()}' if False else f'if ({N}) {{ for my $j (1) {{ return 0; }} }} {S()}', lambda: f'if ({N}) {{ try {{ return 0; }} catch ($e) {{ }} }} {S()}',
        lambda: f'try {{ die "d\\n" unless {T}; }} catch ($e) {{ }} {S()}', lambda: f'{{ return 0 unless {T}; }} {S()}', lambda: f'if ($c) {{ return 0 unless {T}; }} {S()}',
        lambda: f'return 0 unless {T}; if ($c) {{ {S()} }} else {{ {S()} }} {S()}', lambda: f'if ({T}) {{ if ($c) {{ {S()} }} {S()} }}',
        lambda: f'if ({T}) {{ for my $j (1, 2) {{ {S()} }} {S()} }}', lambda: f'if ({T}) {{ while ($t++ < 2) {{ {S()} }} }}', lambda: f'$m //= 5; {S()}', lambda: f'$m //= $k // 1; {S()}',
        lambda: f'$m //= take(1); if ($c) {{ {S()} }} {S()}', lambda: f'if ({T}) {{ {S()} }} else {{ $m //= 1; {S()} }} {S()}', lambda: f'$m //= 2 if $c; {S()}', lambda: f'$m //= $k; {S()}',
        lambda: f'if ($c) {{ $m //= 2; }} {S()}', lambda: f'for my $j (1, 2) {{ {S()} $m //= 2; }}', lambda: f'my $y{next(uid)} = ($m //= 2); {S()}', lambda: f'$m //= 2 for (1); {S()}',
        lambda: f'do {{ {S()} }} while ({T} && $t++ < 2);', lambda: f'do {{ {S()} }} until ({N} || $t++ > 1);', lambda: f'for (; {T}; ) {{ {S()} last; }}',
        lambda: f'for (my $j = 0; {T} && $j < 2; $j++) {{ {S()} }}', lambda: f'if ($c) {{ say "c"; }} elsif ({N}) {{ return 0; }} {S()}',
        lambda: f'if ({N}) {{ return 0; }} elsif ($c) {{ say "c"; }} {S()}', lambda: f'if ({N}) {{ return 0; }} elsif ($c) {{ return 1; }} {S()}',
        lambda: f'return 0 unless {T}; do {{ {S()} }} while ($t++ < 2);', lambda: f'if ({T}) {{ say "t"; }} {S()}', lambda: f'while ({N}) {{ last if $i++ > 1; }} {S()}',
        lambda: f'if ({N}) {{ say "n"; }} elsif ({T}) {{ {S()} }} else {{ {S()} }}', lambda: f'if ({T}) {{ }} else {{ return 0; }} {S()}',
        lambda: f'my Int $x{(u := next(uid))} = {T} ? $m : 0; say "x ", $x{u};', lambda: f'my Int $x{(u := next(uid))} = {N} ? 0 : $m; say "x ", $x{u};',
        lambda: f'my Int $x{(u := next(uid))} = {T} ? $m + (({rng.choice(WE)}) // 0) : 0; say "x ", $x{u};', lambda: f'my Int $x{(u := next(uid))} = ({T} ? $m : $k) // 0; say "x ", $x{u};',
        lambda: f'my Int $x{(u := next(uid))} = 0; $x{u} = $m if {T}; say "x ", $x{u};', lambda: f'my Int $x{(u := next(uid))} = 0; $x{u} = $m unless {N}; say "x ", $x{u};',
        lambda: f'my Int $x{(u := next(uid))} = 0; {T} and $x{u} = $m; say "x ", $x{u};', lambda: f'my Int $x{(u := next(uid))} = 0; $x{u} = $m while {T} && $t++ < 2; say "x ", $x{u};',
        lambda: f'my Int $x{(u := next(uid))} = 0; if ({T} and ($x{u} = $m) > 9) {{ say "big"; }} say "x ", $x{u};', lambda: f'return {T} ? take($m) : 0;',
        lambda: f'$m //= ($m = und()) // 2; {S()}', lambda: f'$k //= 2; $m //= $k; {S()}', lambda: f'$k //= 2; $m //= $k; $k = undef; {S()}', lambda: f'$m ||= 2; {S()}', lambda: f'$m = $m // 2; {S()}',
    ]
    return rng.choice(forms)()

def program(rng):
    uid = iter(range(1, 1000))
    body = region(rng, rng.choice(POS[:22]) if rng.random() < 0.5 else rng.choice(POS), uid)
    wrap = rng.randrange(6)
    if wrap == 1: body = f'for my $o (1, 2) {{ {body} }}'
    if wrap == 2: body = f'for my $o (1, 2) {{ {body} {named(rng.choice(WS), uid)} }}'
    if wrap == 3: body = f'while ($i++ < 3) {{ {body} {named(rng.choice(WS), uid)} }}'
    if wrap == 4: body = f'{body} {named(rng.choice(WS), uid)} {block(rng, uid)}'
    if wrap == 5: body = f'if ($c) {{ {body} }} {block(rng, uid)}'
    return HEAD % ('    ' + body)

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 25)
    seen, progs = set(), []
    while len(progs) < n:
        p = program(rng)
        if p not in seen: seen.add(p); progs.append((f'writes|{len(progs)}', p))
    sys.exit(1 if table(progs, ARGS) else 0)
