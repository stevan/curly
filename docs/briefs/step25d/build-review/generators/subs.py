# subs.py: D391's other half. Something that is not the declaring function's
# own statements writes the variable (a closure made before the test, one
# made in it, a closure in a closure, a map's block in a closure, a named sub
# declared after, a method, a class's sub, an ADJUST, a field's initialiser,
# the default of a named sub's, a closure's and a method's parameter), and is
# called between a test and a read, in each region. The variable is the
# file's or a sub's own `my`. Every one is to be refused; a copy of the build
# that forgets who writes what takes them all, and they run to INTERNAL.
# With no call of the writer (`quiet`) each is still refused: D391 is of the
# variable, not of the path.
import sys
from harness import table

# (what is written before the function's statements or among them, the call)
WRITERS = [
    ('my $w = sub { $m = undef; return 1; };', '$w->();'),
    ('my $w = sub { my $h = sub { $m = undef; return 1; }; return $h->(); };', '$w->();'),
    ('my $w = sub { my @r = map { $m = undef; 1 } 1; return 1; };', '$w->();'),
    ('my $w = sub { my @r = sort { undef $m; $a <=> $b } 2, 1; return 1; };', '$w->();'),
    ('my $w = sub ($x = ($m = undef)) { return 1; };', '$w->();'),
    ('my $w = sub { ($m) = (); return 1; };', '$w->();'),
    ('my $w = sub { $m++; $m = undef if $m > 0; return 1; };', '$w->();'),
    ('sub named() { $m = undef; return 1; }', 'named();'),
    ('sub dflt($x = ($m = undef)) { return 1; }', 'dflt();'),
    ('class W1 { method w() { $m = undef; return 1; } }', 'W1->new->w;'),
    ('class W2 { method w($x = ($m = undef)) { return 1; } }', 'W2->new->w;'),
    ('class W3 { sub w($class) { $m = undef; return 1; } }', 'W3->w;'),
    ('class W4 { ADJUST { $m = undef; } }', 'W4->new;'),
    ('class W5 { field $f = ($m = undef); }', 'W5->new;'),
    ('class W6 { field $f :param //= ($m = undef); }', 'W6->new;'),
]
REGIONS = [
    'if (defined $m) { CALL my Int $n = $m; say "r ", $n; }', 'return 0 unless defined $m; CALL my Int $n = $m; say "r ", $n;',
    'defined $m or die "d\\n"; CALL my Int $n = $m; say "r ", $n;', 'while (defined $m) { CALL my Int $n = $m; say "r ", $n; last; }',
    'my Int $n = defined $m ? $m : 0; say "r ", $n;', 'my $x = defined $m && take($m); say "x ", $x // "u";',
    '$m //= 4; CALL my Int $n = $m; say "r ", $n;', 'if (!defined $m) { say "u"; } else { CALL my Int $n = $m; say "r ", $n; }',
    'say "x ", take($m) if defined $m;', 'for my $j (1, 2) { next unless defined $m; CALL my Int $n = $m; say "r ", $n; }',
]

def programs():
    for wk, (decl, call) in enumerate(WRITERS):
        for rk, region in enumerate(REGIONS):
            for where in ('sub', 'file'):
                for quiet in (False, True):
                    body = region.replace('CALL', '' if quiet else call)
                    lines = ['use v5.42;', 'use experimental "class";', 'sub take(Int $x) returns Int { return $x; }', 'sub val($s) { return $s eq "u" ? undef : $s + 0; }']
                    head = 'my Maybe[Int] $m = val($ARGV[0]);'
                    inner = decl.startswith('my ')
                    if where == 'file':
                        if 'return 0' in body: body = body.replace('return 0', 'exit 0')
                        lines += [head] + ([decl] if inner else []) + [body] + ([] if inner else [decl])
                    else:
                        if not inner: continue   # a named sub or a class sees no `my` of a sub's
                        lines += ['sub f($v) {', '    my Maybe[Int] $m = $v;', '    ' + decl, '    ' + body, '    return 0;', '}', 'f(val($ARGV[0]));']
                    yield f'subs|{wk}|{rk}|{where}|{quiet}', '\n'.join(lines + ['say "end";', ''])

if __name__ == '__main__':
    sys.exit(1 if table(programs(), [('u',), ('5',), ('0',)]) else 0)
