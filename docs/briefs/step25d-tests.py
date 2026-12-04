#!/usr/bin/env python3
# Writes step 25d's golden tests (narrowing: D391 to D397; T970 to T975)
# from tables written by hand, as step 25c's are
# (docs/briefs/step25c-tests.py, whose words on each kind hold here).
# Nothing here asks the compiler.
#
#     python3 docs/briefs/step25d-tests.py 9800
#
# The numbers: SAME from the first, REFUSED from first + 30, FAULT from
# first + 80, and from first + 100 D397's own table: each region of D394
# against where a write of the variable stands, each test of D393, and
# each of D368's writes; every program either one whose read is narrowed,
# which compiles and perl referees, or one whose read is not, refused in
# 25a's words at the read. Which it is, is worked out here by D394's rule
# and by nothing else.
import sys

CLASS = 'use experimental "class";\n'
SAME, REFUSED, FAULT, TABLE = [], [], [], []
def same(name, why, body, stdin=None):
    SAME.append((name, why, body, stdin))
def r(name, why, body, at, message, nth=1):
    REFUSED.append((name, why, body, at, message, nth))
def f(name, why, body, printed, at, message, nth=1, stdin=None):
    FAULT.append((name, why, body, printed, at, message, nth, stdin))

MAYBE = '{} is {}, and this is a Maybe[{}]: it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives {}{} (D368)'
FOREIGN = '; no test narrows {}, which a sub, a method or a default writes (D391): take it into a variable of this block\'s own'
FIELD = '; no test narrows a field, which any method may write (D392): take it into a my of this block and test that'
def NOT(what, t, more=''): return MAYBE.format(what, t, t, t, more)

# ---------------------------------------------------------------- SAME
same('defined', 'A Maybe[T] is a T where a test for defined guards it: a block, an else, a modifier, an arm, the right side of && (D393, D394).', '''sub show(Int $n) returns Str { return "<$n>"; }
sub every_way(Maybe[Int] $m, Maybe[Int] $k) returns Str {
    my Str $out = "";
    if (defined $m) { my Int $n = $m; $out .= show($n); }
    unless (!defined $m) { $out .= show($m); }
    if (!defined($m)) { $out .= "-"; } elsif (defined $k) { $out .= show($m + $k); } else { $out .= show($m); }
    $out .= show($m) if defined $m;
    $out .= show($k) unless !defined $k;
    $out .= defined($k) ? show($k) : "?";
    $out .= "both" if defined($m) && defined($k) && show($m) eq show($k);
    my Int $sum = (defined $m && defined $k) ? $m + $k : 0;
    my Int $either = !defined($m) || !defined($k) ? -1 : $m * $k;
    return "$out $sum $either";
}
say every_way(1, 2);
say every_way(3, undef);
say every_way(undef, 4);
say every_way(undef, undef);''')
same('guards', 'The rest of a block after a statement that leaves when the test fails (D394).', '''sub first(Maybe[Int] $n) returns Int {
    return 0 unless defined $n;
    return $n;
}
sub second(Maybe[Str] $s) returns Str {
    if (!defined $s) {
        say "none";
        return "";
    }
    my Str $t = $s;
    return uc($t);
}
sub third(Maybe[Int] $n) returns Int {
    defined($n) or return -1;
    return $n + 1;
}
sub fourth(Maybe[Int] $n) returns Int {
    die "no number\\n" if !defined $n;
    return $n * 2;
}
say first(4), first(undef), " ", second("ab"), second(undef), " ", third(5), third(undef), " ", fourth(6);
my Int $sum = 0;
my Int @some = (1, 2, 3);
$#some = 4;
for my Maybe[Int] $v (@some) {
    next unless defined $v;
    my Int $n = $v;
    last if $n > 2;
    $sum += $n;
}
say $sum;
try { fourth(undef); } catch ($e) { print "caught: $e"; }''')
same('writes', 'A narrowing holds up to the first statement that writes the variable, whose own right side is still read narrowed (D394, T972).', '''sub steps(Maybe[Int] $m) returns Int {
    my Int $t = 0;
    while (defined $m) {
        $t += $m;
        $m = $m < 3 ? $m + 1 : undef;
    }
    return $t;
}
sub halves(Maybe[Int] $m) returns Str {
    my Str $out = "";
    if (defined $m) {
        my Int $was = $m;
        $m += 10;
        $out = "$was " . ($m // "undef");
    } else {
        $m = 0;
    }
    return $out . " " . ($m // "undef");
}
say steps(1), " ", steps(undef), " ", halves(5), " / ", halves(undef);
my Maybe[Int] $outer = 4;
if (defined $outer) {
    my Int $kept = $outer;
    for my $i (1, 2) { $outer = undef; }
    say $kept, " ", defined($outer) ? "still" : "gone";
}''')
same('default', '$v //= E narrows for the rest of the block when E is of the type (D395).', '''sub port(Maybe[Int] $p, Maybe[Str] $host) returns Str {
    $p //= 80;
    $host //= "localhost";
    my Int $n = $p;
    my Str $h = $host;
    return "$h:$n";
}
sub known() returns Int { return 7; }
sub seven(Maybe[Int] $x) returns Int {
    $x //= known();
    return $x;
}
sub loud(Maybe[Int] $x) returns Int {
    $x //= die "nothing\\n";
    return $x;
}
say port(undef, undef), " ", port(8080, "h"), " ", seven(undef), seven(1), " ", loud(2);''')
same('classes', 'isa and does narrow to what is under the variable\'s type, and a Maybe of an object is defined where it is true (D393, D384).', CLASS + '''role Named { method name; }
role Loud :does(Named) { method shout() returns Str { return uc($self->name); } }
class Shape {
    method name() returns Str { return "shape"; }
    method area() returns Int { return 1; }
}
class Square :isa(Shape) :does(Loud) {
    method name() returns Str { return "square"; }
    method side() returns Int { return 2; }
}
class Plain :does(Named) {
    method name() returns Str { return "plain"; }
}
sub describe(Shape $s) returns Str {
    if ($s isa Square) { return "side " . $s->side . " area " . $s->area; }
    return "area " . $s->area;
}
sub loud(Named $n) returns Str {
    return $n->shout if $n does Loud;
    return $n->name;
}
sub maybe(Maybe[Shape] $s) returns Str {
    if ($s) { my Shape $got = $s; return $got->name; }
    return $s isa Square ? "never" : "nothing";
}
sub side_of(Maybe[Shape] $s) returns Int {
    return $s->side if $s isa Square;
    return 0;
}
say describe(Square->new), " / ", describe(Shape->new), " / ", loud(Square->new), " ", loud(Plain->new);
say maybe(Shape->new), " ", maybe(undef), " ", side_of(Square->new), side_of(Shape->new), side_of(undef);''')
same('line-loop', 'while (my T $v = <H>) is the loop it reads as: the variable is a T in the body, and the store that ends it is not tested (D396).', '''my Int $count = 0;
my Str @seen;
while (my Str $line = <STDIN>) {
    chomp($line);
    my Str $kept = $line;
    push @seen, $kept;
    $count++;
}
say "$count: @seen";''', stdin='x\\ny\\n0')
same('line-loop-defined', 'The same written with defined, and the queue\'s loop, defined of an assignment (D393, D396).', '''my Int @q = (3, 0, 5);
my Int $sum = 0;
while (defined(my Maybe[Int] $x = shift @q)) {
    my Int $n = $x;
    $sum += $n;
}
say $sum;
my Str $all = "";
while (defined(my Str $line = <STDIN>)) {
    chomp($line);
    $all .= "[$line]";
}
say $all;''', stdin='a\\nb\\n')
same('untouched', 'A variable with no type is never narrowed, and what is no region is as it was (D391, D394).', CLASS + '''class Shape { method area { return 1 } }
class Square :isa(Shape) { method side { return 3 } }
my $x = Square->new;
if ($x isa Shape) { say $x->side; }
my Maybe[Int] $m = 3;
do { say defined($m) ? "still" : "gone"; $m = undef; } while (defined $m);
my Maybe[Int] $k = 2;
for (my $i = 0; defined $k; $i++) { say $k // "undef"; $k = undef; }
my Maybe[Int] $w = 1;
if (defined $w && !defined($w = undef)) { say defined($w) ? "still" : "gone"; }
say defined($w) ? "set" : "undef";''')
same('element', 'An element of a typed container, taken into a variable, is narrowed as one (D376, D391).', '''my Int @a = (1);
$a[2] = 3;
my Int $t = 0;
for my $i (0 .. 2) {
    my Maybe[Int] $e = $a[$i];
    next unless defined $e;
    $t += $e;
}
say $t;''')
same('leaving', 'The guards that leave by exit, by last, and written with and (D394).', '''sub fifth(Maybe[Int] $n) returns Int {
    !defined($n) and return -1;
    return $n + 2;
}
my Int $t = 0;
for my Maybe[Int] $v (1, 2, undef, 4) {
    last unless defined $v;
    my Int $n = $v;
    $t += $n;
}
say fifth(1), fifth(undef), " $t";
my Maybe[Int] $code = 3;
exit(3) unless defined $code;
my Int $c = $code;
say $c;''')

# ------------------------------------------------------------- REFUSED
r('truth-of-a-number', 'A defined number may be false: its truth says nothing of defined (D393).', 'my Maybe[Int] $m = 0;\nmy Int $n = $m ? $m : 7;', '= $m', NOT('$n', 'Int'))
r('truth-of-a-string', 'Nor a string\'s (D393).', 'my Maybe[Str] $s = "";\nif ($s) { my Str $t = $s; }', '= $s;', NOT('$t', 'Str'))
r('or-true-branch', 'A || B true says nothing of either (D393).', 'my Maybe[Int] $m = 1;\nmy $c = 1;\nif (defined $m || $c) { my Int $n = $m; }', '= $m;', NOT('$n', 'Int'))
r('and-false-branch', 'A && B false says nothing of either (D393).', 'my Maybe[Int] $m = 1;\nmy $c = 1;\nif (!(defined $m && $c)) { say "no"; }\nunless (defined $m && $c) { my Int $n = $m; }', '= $m;', NOT('$n', 'Int'))
r('until', 'until narrows by its test false (D394).', 'my Maybe[Int] $m;\nuntil (defined $m) { my Int $n = $m; }', '= $m;', NOT('$n', 'Int'))
r('do-while', 'The block of do { } while runs before its test (D394, T975).', 'my Maybe[Int] $m;\ndo { my Int $n = $m; } while (defined $m);', '= $m;', NOT('$n', 'Int'))
r('for-test', 'No part of a for (;;) is a region (D394).', 'my Maybe[Int] $m = 1;\nfor (my $i = 0; defined $m; $i++) { my Int $n = $m; $m = undef; }', '= $m;', NOT('$n', 'Int'))
r('write-in-the-test', 'A test with a write of the variable narrows nothing (T970).', 'my Maybe[Int] $m = 3;\nif (defined $m && !defined($m = undef)) { my Int $n = $m; }', '= $m;', NOT('$n', 'Int'))
r('write-in-an-elsif', 'A write in an elsif\'s test ends what the tests before it said (T970).', 'my Maybe[Int] $m = 3;\nif (!defined $m) { say "none"; } elsif (defined($m = undef)) { say "set"; } else { my Int $n = $m; }', '= $m;', NOT('$n', 'Int'))
r('write-in-the-guard', 'A guard whose own test writes the variable (T970).', 'sub go(Maybe[Int] $m) {\n    return "left" unless defined($m) && !defined($m = undef);\n    my Int $n = $m;\n    return "end";\n}', '= $m;', NOT('$n', 'Int'))
r('guard-with-an-else', 'A guard has no else (T974).', 'sub go(Maybe[Int] $m) {\n    if (!defined $m) { return "left"; } else { $m = undef; }\n    my Int $n = $m;\n    return "end";\n}', '= $m;', NOT('$n', 'Int'))
r('guard-in-an-elsif', 'A guard is the one arm of its if (T974).', 'sub go(Maybe[Int] $m, $c) {\n    if ($c) { say "c"; } elsif (!defined $m) { return "left"; }\n    my Int $n = $m;\n    return "end";\n}', '= $m;', NOT('$n', 'Int'))
r('guard-that-may-stay', 'A guard\'s last statement leaves, with no modifier of its own (T974).', 'sub go(Maybe[Int] $m, $quiet) {\n    if (!defined $m) { say "undef"; return "left" if $quiet; }\n    my Int $n = $m;\n    return "end";\n}', '= $m;', NOT('$n', 'Int'))
r('after-the-write', 'From the statement that writes it on, the variable is as declared (D394).', 'my Maybe[Int] $m = 3;\nif (defined $m) {\n    $m = undef;\n    my Int $n = $m;\n}', '= $m;', NOT('$n', 'Int'))
r('after-the-assignment', 'The right side of $v = E is read narrowed, and nothing after it (T972).', 'sub next_of(Int $x) returns Maybe[Int] { return $x < 3 ? $x + 1 : undef; }\nmy Maybe[Int] $m = 1;\nif (defined $m) {\n    $m = next_of($m);\n    my Int $n = $m;\n}', '= $m;', NOT('$n', 'Int'))
r('assignment-does-not-narrow', 'An assignment narrows nothing (D395).', 'my Maybe[Int] $m;\n$m = 5;\nmy Int $n = $m;', '= $m;', NOT('$n', 'Int'))
r('default-of-any', '$v //= E narrows only when E is of the type: an Any may be undef (T975).', 'sub f() { return undef; }\nmy Maybe[Int] $m;\n$m //= f();\nmy Int $n = $m;', '= $m;', NOT('$n', 'Int'))
r('default-with-a-modifier', 'A $v //= E that may not run narrows nothing (T975).', 'my Maybe[Int] $m;\nmy $c = 0;\n$m //= 5 if $c;\nmy Int $n = $m;', '= $m;', NOT('$n', 'Int'))
r('default-of-a-maybe', 'Nor one whose E is a Maybe (D395).', 'my Maybe[Int] $m;\nmy Maybe[Int] $k;\n$m //= $k;\nmy Int $n = $m;', '= $m;', NOT('$n', 'Int'))
r('written-by-a-sub', 'A variable a named sub writes is narrowed by no test, and the refusal says so (D391).', 'my Maybe[Int] $m = 3;\nsub clear() { $m = undef; }\nif (defined $m) { clear(); my Int $n = $m; }', '= $m;', NOT('$n', 'Int', FOREIGN.format('$m')))
r('written-by-a-closure', 'Nor one a closure writes (D391).', 'my Maybe[Int] $m = 3;\nmy $clear = sub { $m = undef; };\nif (defined $m) { $clear->(); my Int $n = $m; }', '= $m;', NOT('$n', 'Int', FOREIGN.format('$m')))
r('written-by-a-default', "Nor one a signature's default writes (T973).", 'my Maybe[Int] $m = 3;\nsub f($p = ($m = undef)) { return 1; }\nif (defined $m) { f(); my Int $n = $m; }', '= $m;', NOT('$n', 'Int', FOREIGN.format('$m')))
r('written-by-a-method', 'Nor one a method writes (T973).', CLASS + 'my Maybe[Int] $m = 3;\nclass K { method clear() { $m = undef; return 1; } }\nif (defined $m) { K->new->clear; my Int $n = $m; }', '= $m;', NOT('$n', 'Int', FOREIGN.format('$m')))
r('written-by-an-adjust', 'Nor one an ADJUST writes (T973).', CLASS + 'my Maybe[Int] $m = 3;\nclass K { ADJUST { $m = undef; } }\nif (defined $m) { K->new; my Int $n = $m; }', '= $m;', NOT('$n', 'Int', FOREIGN.format('$m')))
r('field', 'A field is not narrowed: any method may write it (D392).', CLASS + 'class Node {\n    field Maybe[Int] $v :param = undef;\n    method get() returns Int {\n        if (defined $v) { my Int $n = $v; return $n; }\n        return 0;\n    }\n}', '= $v;', NOT('$n', 'Int', FIELD))
r('into-a-sub', 'A narrowing does not go into a sub written in the region (D394).', 'my Maybe[Int] $m = 3;\nif (defined $m) {\n    my $f = sub { my Int $n = $m; return $n; };\n}', '= $m;', NOT('$n', 'Int'))
r('another-variable', 'A variable is its declaration: an inner my of the name was not tested (D391).', 'my Maybe[Int] $m = 3;\nif (defined $m) {\n    my Maybe[Int] $m;\n    my Int $n = $m;\n}', '= $m;', NOT('$n', 'Int'))
r('isa-not-under', 'isa of a class that is not under the variable\'s type narrows nothing (D393).', CLASS + 'class Shape { }\nclass Square :isa(Shape) { method side() { return 1; } }\nclass Other { method side() { return 2; } }\nmy Shape $s = Square->new;\nif ($s isa Other) { say $s->side; }', 'side;', '->side: Shape has no method side, and this is a Shape by its type (D384); Square and Other have one: a variable with no type calls whatever its object has')
r('isa-false-branch', 'isa false says nothing (D393).', CLASS + 'class Shape { }\nclass Square :isa(Shape) { method side() { return 1; } }\nmy Shape $s = Square->new;\nif (!($s isa Square)) { say "no"; } else { say $s->side; }\nunless ($s isa Square) { say $s->side; }', 'side; }', '->side: Shape has no method side, and this is a Shape by its type (D384); Square has one: a variable with no type calls whatever its object has', 2)
TAKE = 'sub take(Int $x) { return 1; }\nsub pair($p, $q) { return 1; }\nsub pick() { return 3; }\nmy Maybe[Int] $m = 3;\nmy $z;\n'
r('write-in-an-arm', 'An arm with a write of the variable anywhere in it is not narrowed (T971).', TAKE + 'my $r = defined($m) ? pair($m = undef, take($m)) : 0;', '$m)) : 0', NOT('the parameter $x of take', 'Int'))
r('write-in-the-statement', 'A statement with a write of the variable is not narrowed, but the right side of $v = E (T972).', TAKE + 'if (defined $m) { $z = pair($m = undef, take($m)); }', '$m)); }', NOT('the parameter $x of take', 'Int'))
r('write-then-test', 'A test with a write of the variable says nothing of it, defined of the assignment itself apart (D393).', TAKE + 'if (($m = pick()) && defined $m) { take($m); }', '$m); }', NOT('the parameter $x of take', 'Int'))
r('in-a-closure-of-its-own', 'A variable is narrowed in the function that declares it, and a closure is another (D391).', 'my Maybe[Int] $m = 3;\nmy $f = sub { if (defined $m) { my Int $n = $m; return $n; } return 0; };', '= $m;', NOT('$n', 'Int'))
r('field-written', 'A field a method writes is a field still, and its refusal a field\'s (D392).', CLASS + 'class Node {\n    field Maybe[Int] $v :param = undef;\n    method clear() { $v = undef; return 1; }\n    method get() returns Int {\n        if (defined $v) { my Int $n = $v; return $n; }\n        return 0;\n    }\n}', '= $v;', NOT('$n', 'Int', FIELD))
r('field-guarded', 'A field after a guard of it: the refusal says what a field is (D392).', CLASS + 'class Node {\n    field Maybe[Int] $next :param = undef;\n    method get() returns Int {\n        return 0 unless defined $next;\n        return $next;\n    }\n}', '$next;\n    }', NOT('what Node->get returns', 'Int', FIELD))
r('and-false-says-nothing', 'A && B false says nothing, of what A says when false neither (D393).', 'my Maybe[Int] $m = 3;\nmy $c = 0;\nif (!(!defined($m) && $c)) { my Int $n = $m; }', '= $m;', NOT('$n', 'Int'))
r('guard-first-arm-leaves', 'An if with more arms than one is no guard, whichever of them leaves (T974).', 'sub go(Maybe[Int] $m, $c) {\n    if ($c) { return "c"; } elsif (!defined $m) { say "x"; }\n    my Int $n = $m;\n    return "end";\n}', '= $m;', NOT('$n', 'Int'))
r('or-assign', 'Only //= is a default that narrows (D395).', 'my Maybe[Int] $m;\n$m ||= 5;\nmy Int $n = $m;', '= $m;', NOT('$n', 'Int'))

# --------------------------------------------------------------- FAULT
f('line-loop', 'The line is held to the type as the body is entered (D396).', 'my Int $sum = 0;\nsay "before";\nwhile (my Int $n = <STDIN>) {\n    $sum += $n;\n}\nsay $sum;', 'before\n', 'while (my Int $n', 'type: $n is Int, and was given a Str', stdin='4\\n5\\n')
f('loop-of-a-shift', 'Only a read of a line is the loop of D396: a shift is stored and tested as any read of an element is (D376).', 'my Int @q = (1, 2);\nwhile (my Int $x = shift @q) {\n    say $x;\n}\nsay "after";', '1\n2\n', 'while (my Int $x', 'type: $x is Int, and was given undef')
f('loop-of-a-defined-shift', 'Nor is defined of a shift a read of a line: the store that ends the loop is tested (D396, D376).', 'my Int @q = (0, 2);\nwhile (defined(my Int $x = shift @q)) {\n    say $x;\n}\nsay "after";', '0\n2\n', 'while (defined(my Int $x', 'type: $x is Int, and was given undef')
f('maybe-receiver', 'A Maybe[C] receiver nothing tested is still the fault it was (D387).', CLASS + 'class Node { method v() returns Int { return 1; } }\nsub get(Maybe[Node] $n) returns Int { return $n->v; }\nsay get(Node->new);\nsay get(undef);', '1\n', 'return $n->v', 'undef where an object is wanted')

# ------------------------------------------------- D397's table
# One sub, `go`, whose parameter `$m` is the variable; `take` wants an
# Int, so `take($m)` compiles only where `$m` is narrowed, and is refused
# in 25a's words where it is not.
HEAD = '''sub take(Int $x) { say "took $x"; return 1; }
sub bump(Int $x) returns Int { return $x + 1; }
'''
TEST = 'defined $m'
# Each region: the lines of `go`'s body, given the statements of the block
# the read stands in (or the one statement, or the expression).
BLOCKS = {
    'if': lambda t, b: [f'if ({t}) {{', *b, '}'],
    'unless-not': lambda t, b: [f'unless (!({t})) {{', *b, '}'],
    'elsif': lambda t, b: [f'if ($c) {{ say "c"; }} elsif ({t}) {{', *b, '}'],
    'else-of-not': lambda t, b: [f'if (!({t})) {{ say "no"; }} else {{', *b, '}'],
    'while': lambda t, b: [f'while ({t}) {{', *b, 'last;', '}'],
    'until-not': lambda t, b: [f'until (!({t})) {{', *b, 'last;', '}'],
    'guard-unless': lambda t, b: [f'return "left" unless {t};', *b],
    'guard-if-not': lambda t, b: [f'return "left" if !({t});', *b],
    'guard-or': lambda t, b: [f'{t} or return "left";', *b],
    'guard-block': lambda t, b: [f'if (!({t})) {{ say "none"; return "left"; }}', *b],
    'guard-die': lambda t, b: [f'die "none\\n" unless {t};', *b],
}
# Where a write stands, the statements of the block, and whether the read
# `take($m)` is narrowed, by D394: statements before the first that has a
# write are; that statement and those after it are not, but the right
# side of `$m = E;`.
PLACES = [
    ('none', ['take($m);'], True),
    ('after', ['take($m);', '$m = undef;'], True),
    ('before', ['$m = undef;', 'take($m);'], False),
    ('in-a-bare-block-after', ['{ take($m); $m = undef; }'], False),
    ('in-a-loop-after', ['for my $i (1, 2) { take($m); $m = undef; }'], False),
    ('in-a-branch-before', ['if ($c) { $m = undef; }', 'take($m);'], False),
    ('own-right-side', ['$m = bump($m);'], True),
    ('after-own-right-side', ['$m = bump($m);', 'take($m);'], False),
    ('in-a-map-before', ['my @r = map { $m = undef; $_ } (1);', 'take($m);'], False),
    ('in-a-closure', ['my $f = sub { $m = undef; };', 'take($m);'], None),   # written by a sub: never narrowed
]
REFUSAL = NOT('the parameter $x of take', 'Int')
def program(lines, calls):
    body = '\n'.join('    ' + l for l in lines)
    return HEAD + f'sub go(Maybe[Int] $m, $c) {{\n{body}\n    return "end";\n}}\n' + '\n'.join(calls)
FULL = ('if', 'while', 'guard-unless')
for region, make in BLOCKS.items():
    for place, block, narrowed in PLACES:
        if region not in FULL and place not in ('none', 'after', 'before'):
            continue
        dies = region == 'guard-die'
        calls = ['say go(3, 0);'] + ([] if dies else ['say go(undef, 0);'])
        TABLE.append((f'{region}-{place}', f'The {region} region, a write {place} (D394).', program(make(TEST, block), calls), narrowed, FOREIGN.format('$m') if narrowed is None else ''))
# The regions that are one statement or an expression: narrowed with no
# write, and not at all with one anywhere in them.
ONES = {
    'modifier-if': 'take($m) if {t};',
    'modifier-unless': 'take($m) unless !({t});',
    'arm': 'my $r = ({t}) ? take($m) : 0;',
    'else-arm': 'my $r = !({t}) ? 0 : take($m);',
    'and': 'my $r = ({t}) && take($m);',
    'or': 'my $r = !({t}) || take($m);',
}
for region, line in ONES.items():
    TABLE.append((f'{region}-none', f'The {region} region, no write (D394).', program([line.replace('{t}', TEST)], ['say go(3, 0);', 'say go(undef, 0);']), True, ''))
    TABLE.append((f'{region}-test-writes', f'The {region} region, a write in its test (T970).', program([line.replace('{t}', 'defined($m) && !defined($m = undef)')], ['say go(3, 0);']), False, ''))
# Each test of D393, in an if's block with no write.
TESTS = [
    ('defined-parens', 'defined($m)', True), ('not-not', '!(!defined $m)', True), ('not-word', 'not !defined($m)', True),
    ('and-left', 'defined $m && $c == 0', True), ('and-right', '$c == 0 && defined $m', True), ('and-word', 'defined $m and $c == 0', True),
    ('or', 'defined $m || $c == 0', False), ('or-word', 'defined $m or $c', False), ('not-and', 'not defined $m && $c', False),
    ('defined-of-or', 'defined($m // $c)', False), ('truth', '$m', False), ('compared', '$m == 3', False),
]
for name, test, narrowed in TESTS:
    TABLE.append((f'test-{name}', f'The test {test} (D393).', program(BLOCKS['if'](test, ['take($m);']), ['say go(3, 0);'] + (['say go(undef, 0);'] if narrowed else [])), narrowed, ''))
# Each of D368's writes, before the read in an if's block: none leaves the
# read narrowed. (A Str, for the writes that are a string's.)
STR = lambda lines: (HEAD.replace('Int $x) { say', 'Str $x) { say').replace('sub bump(Int $x) returns Int { return $x + 1; }\n', '')
                     + 'sub go(Maybe[Str] $m, $c) {\n' + '\n'.join('    ' + l for l in lines) + '\n    return "end";\n}\nsay go("3", 0);')
WRITES = [
    ('assign', '$m = undef;', 'Int'), ('add-assign', '$m += 1;', 'Int'), ('increment', '$m++;', 'Int'), ('decrement', '--$m;', 'Int'),
    ('undef', 'undef $m;', 'Int'), ('list-assign', '($m, my $z) = (1, 2);', 'Int'), ('default-assign', '$m //= 5 if $c;', 'Int'),
    ('readline', '$m = <STDIN>;', 'Str'), ('subst', '$m =~ s/3/4/;', 'Str'), ('trans', '$m =~ tr/3/4/;', 'Str'),
    ('chomp', 'chomp($m);', 'Str'), ('concat-assign', '$m .= "x";', 'Str'),
]
for name, write, t in WRITES:
    lines = BLOCKS['if'](TEST, [write, 'take($m);'])
    TABLE.append((f'write-{name}', f'The write {write} before the read (D368, D394).', program(lines, ['say go(3, 0);']) if t == 'Int' else STR(lines), False, '' if t == 'Int' else 'Str'))


def write(first):
    assert len(SAME) <= 30 and len(REFUSED) <= 50 and len(FAULT) <= 20
    n = first
    head = lambda stdin: '' if stdin is None else f'# stdin: {stdin}\n'
    for name, why, body, stdin in SAME:
        open(f't/{n}-types-narrow-{name}.pl', 'w', encoding='utf-8').write(f'{head(stdin)}# {why}\nuse v5.42;\n{body}\n')
        n += 1
    def refused(path, why, body, at, message, nth=1, off=0):
        program = f'# kind: refused\n# {why}\nuse v5.42;\n{body}\n'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            assert at in program[k + 1:], (path, at)
            k = program.index(at, k + 1)
        k += off
        line = program.count('\n', 0, k) + 1
        col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {message}\nexit: 1\n')
    n = first + 30
    for name, why, body, at, message, nth in REFUSED:
        refused(f't/{n}-types-narrow-ref-{name}', why, body, at, message, nth)
        n += 1
    n = first + 80
    for name, why, body, printed, at, message, nth, stdin in FAULT:
        program = f'# kind: fault\n{head(stdin)}# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-types-narrow-fault-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{printed}fault: {message} at {path}.pl line {line}.\nexit: 1\n')
        n += 1
    n = first + 100
    for name, why, body, narrowed, more in TABLE:
        if narrowed:
            open(f't/{n}-types-held-{name}.pl', 'w', encoding='utf-8').write(f'# {why} The read is narrowed.\nuse v5.42;\n{body}\n')
        else:
            t = 'Str' if more == 'Str' else 'Int'
            message = NOT('the parameter $x of take', t, more if more != 'Str' else '')
            refused(f't/{n}-types-held-ref-{name}', f'{why} The read is not narrowed.', body, 'take($m', message, off=5)
        n += 1
    return n


if __name__ == '__main__':
    print(write(int(sys.argv[1])) - 1)
