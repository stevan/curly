#!/usr/bin/env python3
# Writes step 25b-ii's golden tests (what a reference's container holds,
# `ArrayRef[T]` and `HashRef[T]`: D377, and D382 for what the build chose)
# from three tables written by hand, as step 25b-i's are
# (docs/briefs/step25b-tests.py, whose words on each kind hold here).
# Nothing here asks the compiler.
#
#     python3 docs/briefs/step25b-ii-tests.py 9500
#
# The numbers: SAME from the first, REFUSED from first + 30, FAULT from
# first + 70.
import sys

CLASS = 'use experimental "class";\n'
SAME, REFUSED, FAULT = [], [], []
def same(name, why, body, kind='same'):
    SAME.append((name, why, body, kind))
def r(name, why, body, at, message, nth=1):
    REFUSED.append((name, why, body, at, message, nth))
def f(name, why, body, printed, at, message, nth=1):
    FAULT.append((name, why, body, printed, at, message, nth))

TOTAL = '''sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
'''

# ---------------------------------------------------------------- SAME
same('references', 'A reference to a typed container is of the type of its stamp: to a sub, back from one, and stored through (D377).', TOTAL + '''my Int @ints = (1, 2, 3);
say total(\\@ints);
my ArrayRef[Int] $r = \\@ints;
push @$r, 4;
$r->[0] = 10;
say "@ints ", total($r);
my Str %name = (a => "x");
my HashRef[Str] $h = \\%name;
$h->{b} = "y";
say join ",", map { "$_=$name{$_}" } sort keys %name;
sub evens(Int $upto) returns ArrayRef[Int] {
    my Int @e = grep { $_ % 2 == 0 } 1 .. $upto;
    return \\@e;
}
my ArrayRef[Int] $e = evens(8);
say "@$e ", total(evens(4));
sub index_of(ArrayRef[Str] $words) returns HashRef[Int] {
    my Int %at;
    $at{ $words->[$_] } = $_ for 0 .. $#$words;
    return \\%at;
}
my Str @w = ("a", "b", "c");
my $at = index_of(\\@w);
say join ",", map { "$_=$at->{$_}" } sort keys %$at;''')
same('written-here', '[ ... ] and { ... } written at a typed place are made with its stamp: an assignment, a default, an argument, what a sub returns (D377).', TOTAL + '''my ArrayRef[Int] $r = [1, 2, 3];
say total($r), " ", total([4, 5, 6]);
my @words = ("7", "8");
say total([map { int($_) } @words]);
my @plain = (1, 2);
say total([@plain]), " ", total([@plain, 3, @plain]);
$r = [];
push @$r, 5;
push @$r, 6;
say "@$r";
my HashRef[Str] $h = { a => "x", b => "y" };
$h = { (map { ($_ => $h->{$_}) } sort keys %$h), c => "z" };
say join ",", map { "$_=$h->{$_}" } sort keys %$h;
my HashRef[Num] $price = {};
$price->{pear} = 1.5;
$price->{fig} = 2;
say $price->{pear} + $price->{fig};
sub squares(Int $n) returns ArrayRef[Int] {
    return [map { $_ * $_ } 1 .. $n];
}
sub pair(Str $k, Int $v) returns HashRef[Int] {
    return { $k => $v };
}
sub last_one(Int $n) returns ArrayRef[Int] { [$n] }
say total(squares(3)), " ", pair("k", 9)->{k}, " ", total(last_one(4));
sub count(ArrayRef[Int] $xs = [1, 2]) { return scalar(@$xs); }
sub count_or(ArrayRef[Int] $xs //= [1, 2, 3]) { return scalar(@$xs); }
say count(), count([]), count_or(undef), count_or([1]);
my ArrayRef[Int] $again = ([8, 9]);
say total($again);''')
same('maybe', 'A Maybe of a typed reference: undef, or a reference to a container of the stamp (D377, D366).', TOTAL + '''my Maybe[ArrayRef[Int]] $m;
say defined($m) ? "set" : "undef";
$m //= [1, 2];
say total($m // die "none");
$m //= [9];
say "@$m";
$m = undef;
$m ||= [3];
say "@$m";
sub find(Str $k) returns Maybe[HashRef[Int]] {
    my Int %h = (n => 1);
    return $k eq "n" ? \\%h : undef;
}
my $got = find("n");
my Int $n = $got->{n};
say $n, " ", defined(find("zz")) ? "found" : "none";
sub first_of(Maybe[ArrayRef[Str]] $xs) returns Str {
    return defined($xs) ? ($xs->[0] // "empty") : "nothing";
}
my Str $none = first_of(undef);
my Str $empty = first_of([]);
say "$none $empty ", first_of(["a"]);''')
same('objects', "A class's and a role's name in a reference's type: the stamp is the class or the role, and what is stored may be of a class below it (D377, D378).", CLASS + '''role Named {
    method name;
}
class Shape :does(Named) {
    method name() { return "shape"; }
    method area() { return 0; }
}
class Square :isa(Shape) {
    field Int $side :param;
    method name() { return "square"; }
    method area() { return $side * $side; }
}
sub areas(ArrayRef[Shape] $shapes) returns Int {
    my Int $t = 0;
    $t += $_->area for @$shapes;
    return $t;
}
sub names(HashRef[Named] $of) returns Str {
    return join ",", map { $_ . "=" . $of->{$_}->name } sort keys %$of;
}
my Shape @shapes = (Shape->new, Square->new(side => 2));
push @shapes, Square->new(side => 3);
say areas(\\@shapes), " ", areas([Square->new(side => 4)]);
my Named %who = (a => Shape->new);
$who{b} = Square->new(side => 1);
say names(\\%who), " ", names({ z => Square->new(side => 1) });''')
same('untyped-and-any', 'ArrayRef alone takes a reference to any array, a typed one too; ArrayRef[Any] is ArrayRef (D377).', '''sub count(ArrayRef $xs) returns Int { return scalar(@$xs); }
sub keys_of(HashRef[Any] $h) returns Int { return scalar(keys %$h); }
sub loose(ArrayRef[Any] $xs) { push @$xs, "anything"; return scalar(@$xs); }
my Int @ints = (1, 2);
my ArrayRef[Int] $r = \\@ints;
my ArrayRef $plain = $r;
my @any = (1, "two");
say count($r), count($plain), count(\\@any), count([1, "x", [2]]);
my Str %h = (a => "b");
say keys_of(\\%h), keys_of({ a => [1] });
say loose(\\@any), " ", ref($r), " ", ref(\\%h);
my ArrayRef[Any] $mixed = [1, "two", [3]];
say scalar(@$mixed);''')
same('loops-and-fields', 'A typed reference as a loop\'s variable, a field and a parameter of a method (D377).', CLASS + '''class Matrix {
    field ArrayRef[Num] $cells :param :reader;
    field ArrayRef[Str] $labels = ["x", "y"];
    field HashRef[Int] $seen = {};
    method label(Int $i) returns Str { return $labels->[$i] // "?"; }
    method scale(Num $by) returns ArrayRef[Num] {
        return [map { $_ * $by } @$cells];
    }
    method saw(Str $k) returns Int { return ++$seen->{$k}; }
}
my Num @c = (1, 2.5);
my $m = Matrix->new(cells => \\@c);
my ArrayRef[Num] $twice = $m->scale(2);
say "@$twice ", $m->label(1), $m->label(5), " ", $m->saw("a"), $m->saw("a");
push @c, 4;
say scalar(@{ $m->cells });
my Int @a = (1, 2);
my Int @b = (3);
for my ArrayRef[Int] $row (\\@a, \\@b) {
    say scalar(@$row);
}''')
same('made-anew', 'A [ ... ] at a typed place is a new container, stamped each time it is made; a copy of a typed container has no stamp until one is written at a typed place (D377, D374).', '''my ArrayRef @rows;
for my Int $i (1 .. 3) {
    my ArrayRef[Int] $row = [$i, $i * 2];
    push @rows, $row;
}
say join "|", map { "@$_" } @rows;
my Int @ints = (1, 2);
my ArrayRef[Int] $copy = [@ints];
push @$copy, 3;
say "@ints / @$copy";
my $loose = [@ints];
push @$loose, "four";
say "@$loose";
sub maker() {
    return sub() returns ArrayRef[Str] { return ["new"]; };
}
my $make = maker();
my ArrayRef[Str] $one = $make->();
my ArrayRef[Str] $two = $make->();
push @$one, "more";
say "@$one / @$two";''')
same('before-its-my', "A reference to a file's typed array taken in a named sub before its my has run: the stamp is on already (T959, D377).", '''say first();
my Int @a = (5);
say first();
sub first() returns Int {
    my ArrayRef[Int] $r = \\@a;
    push @$r, 1;
    return $r->[0] // 0;
}''')

# ------------------------------------------------------------- REFUSED
IS = '{} is {}, and this is {}{} (D368)'
STR_HINT = ': a string is made a number by + 0, and a whole one by int(...)'
def EXACT(kind, copy, each, t): return f": a reference's type is its {kind}'s, exactly (D377); a copy is made with this type where {copy} is written straight at a place of it, my {t} $copy = {copy}, each {each} tested as it is stored"
def ARRAY(t): return EXACT('array', '[ @$x ]', 'element', t)
def HASH(t): return EXACT('hash', '{ %$x }', 'value', t)
NAMES = 'the type {0}: the types are Int, Num, Str, Bool, Any, Maybe[T], ArrayRef, HashRef, CodeRef, ArrayRef[T], HashRef[T], and the name of a class or a role of the program (D366), and no class or role is called {0}'

# ---- how the type is written (D377, D379, D375)
r('nested', 'No type inside a type yet (D379).', 'my ArrayRef[ArrayRef[Int]] $rows = [];', 'ArrayRef[Int]', 'ArrayRef[ArrayRef[...]]: no type inside a type yet (D379); ArrayRef[ArrayRef] says each is a reference')
r('nested-hash', 'No type inside a type yet (D379).', 'sub f(HashRef[ArrayRef[Str]] $h) { return 1; }', 'ArrayRef', 'HashRef[ArrayRef[...]]: no type inside a type yet (D379); HashRef[ArrayRef] says each is a reference')
r('of-maybe', 'An element is of its type or undef already (D375).', 'my ArrayRef[Maybe[Int]] $r = [];', 'Maybe', 'ArrayRef[Maybe[...]]: an element of a typed array is of its type or undef already (D375); write the type alone')
r('hash-of-maybe', 'A value is of its type or undef already (D375).', 'my HashRef[Maybe[Str]] $h = {};', 'Maybe', 'HashRef[Maybe[...]]: an element of a typed hash is of its type or undef already (D375); write the type alone')
r('of-maybe-alone', 'Maybe takes a type.', 'my ArrayRef[Maybe] $r = [];', 'Maybe', 'ArrayRef[Maybe[...]]: an element of a typed array is of its type or undef already (D375); write the type alone')
r('coderef-of', 'ArrayRef and HashRef are the references whose container has a type.', 'my CodeRef[Int] $c = sub { 1 };', 'CodeRef', 'CodeRef[Int]: CodeRef holds nothing a type says; Maybe, ArrayRef and HashRef alone take a type in brackets (D366, D377)')
r('unknown-inside', "What is in the brackets is one of the types (D366).", 'my ArrayRef[Dog] $pack = [];', 'Dog', NAMES.format('Dog'))
r('bare', 'A typed reference with nothing assigned would be undef (D369).', 'my ArrayRef[Int] $r;', 'my', 'my ArrayRef[Int] $r with nothing assigned to it: it would be undef, which an ArrayRef[Int] is not; give it a value, or declare it Maybe[ArrayRef[Int]] (D369)')
# ---- exactly (D377)
r('int-as-num', 'An Int array is no ArrayRef[Num]: a Num could be stored through it (D377).', 'my Int @a = (1);\nmy ArrayRef[Num] $r = \\@a;', '=', IS.format('$r', 'ArrayRef[Num]', 'an ArrayRef[Int]', ARRAY('ArrayRef[Num]')), 2)
r('str-as-int', "A reference whose own type cannot fit (D379).", 'my Str @strs = ("a");\nmy ArrayRef[Int] $r = \\@strs;', '=', IS.format('$r', 'ArrayRef[Int]', 'an ArrayRef[Str]', ARRAY('ArrayRef[Int]')), 2)
r('class-below', 'A Square array is no ArrayRef[Shape]: a Shape could be stored through it (D377).', CLASS + 'class Shape { }\nclass Square :isa(Shape) { }\nmy Square @sq;\nmy ArrayRef[Shape] $r = \\@sq;', '=', IS.format('$r', 'ArrayRef[Shape]', 'an ArrayRef[Square]', ARRAY('ArrayRef[Shape]')))
r('hash-values', "A hash's reference is held to its values' type (D377).", 'my Int %h;\nmy HashRef[Str] $r = \\%h;', '=', IS.format('$r', 'HashRef[Str]', 'a HashRef[Int]', HASH('HashRef[Str]')))
r('passed', 'A typed reference passed where another type is wanted (D373, D377).', 'sub total(ArrayRef[Int] $xs) { return 1; }\nmy ArrayRef[Str] $s = ["a"];\nsay total($s);', '$s)', IS.format('the parameter $xs of total', 'ArrayRef[Int]', 'an ArrayRef[Str]', ARRAY('ArrayRef[Int]')))
r('passed-reference', 'A reference to a typed array passed where another type is wanted (D373, D379).', 'sub total(ArrayRef[Int] $xs) { return 1; }\nmy Str @strs;\nsay total(\\@strs);', '\\@strs)', IS.format('the parameter $xs of total', 'ArrayRef[Int]', 'an ArrayRef[Str]', ARRAY('ArrayRef[Int]')))
r('returned', 'What a sub returns, a reference to a container of another type (D377).', 'sub f() returns ArrayRef[Int] {\n    my Str @s;\n    return \\@s;\n}', '\\@s', IS.format('what f returns', 'ArrayRef[Int]', 'an ArrayRef[Str]', ARRAY('ArrayRef[Int]')))
r('array-for-hash', 'An array is no hash.', 'my Int @a;\nmy HashRef[Int] $h = \\@a;', '=', IS.format('$h', 'HashRef[Int]', 'an ArrayRef[Int]', ''))
r('array-for-plain-hash', 'A typed array\'s reference is an ArrayRef, and no HashRef.', 'my Int @a;\nmy HashRef $h = \\@a;', '=', IS.format('$h', 'HashRef', 'an ArrayRef[Int]', ''))
r('hash-for-plain-array', 'A typed hash\'s reference is a HashRef, and no ArrayRef.', 'my Str %h;\nsub f(ArrayRef $xs) { return 1; }\nf(\\%h);', '\\%h)', IS.format('the parameter $xs of f', 'ArrayRef', 'a HashRef[Str]', ''))
r('brackets-for-braces', 'A [ ... ] is no hash.', 'my HashRef[Int] $h = [1, 2];', '=', IS.format('$h', 'HashRef[Int]', 'an ArrayRef', ''))
r('not-a-reference', 'A number is no reference.', 'my ArrayRef[Int] $r = 5;', '=', IS.format('$r', 'ArrayRef[Int]', 'an Int', ''))
r('maybe-untyped', 'A Maybe of a reference is no reference.', 'my Maybe[ArrayRef[Int]] $m;\nmy ArrayRef[Int] $r = $m;', '=', IS.format('$r', 'ArrayRef[Int]', 'a Maybe[ArrayRef[Int]]', ': it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives ArrayRef[Int]'))
r('representation', 'An instance of a class with a representation has no stamp (D377).', CLASS + 'class Stack :repr(ARRAY) { }\nmy ArrayRef[Int] $r = Stack->new;', '=', IS.format('$r', 'ArrayRef[Int]', 'a Stack', ''))
# ---- a plain value written where it cannot go (D379)
r('item', 'A plain value in a [ ... ] written at a typed place (D379).', 'my ArrayRef[Int] $r = [1, "two"];', '"two"', IS.format('an element of this ArrayRef[Int]', 'Int', 'a Str', STR_HINT))
r('hash-item', "A hash's values are every second item (D379).", 'my HashRef[Int] $h = { a => 1, b => "two" };', '"two"', IS.format('an element of this HashRef[Int]', 'Int', 'a Str', STR_HINT))
r('argument-item', 'A plain value in an argument written at a typed parameter (D379).', 'sub total(ArrayRef[Int] $xs) { return 1; }\nsay total([1, true]);', 'true', IS.format('an element of this ArrayRef[Int]', 'Int', 'a Bool', ': a Bool is no Str and no Int here (D366); say which it is to be, ? 1 : 0'))
r('returned-item', 'A plain value in what a sub returns (D379).', 'sub f() returns ArrayRef[Bool] {\n    return [true, 1];\n}', '1]', IS.format('an element of this ArrayRef[Bool]', 'Bool', 'an Int', ': the Bools are true and false, and what a comparison, ! or defined gives'))
r('default-item', "A plain value in a parameter's default (D379).", 'sub f(ArrayRef[Int] $xs = ["x"]) { return 1; }', '"x"', IS.format('an element of this ArrayRef[Int]', 'Int', 'a Str', STR_HINT))
r('class-item', 'What is no object of the class (D378, D379).', CLASS + 'class P { }\nmy ArrayRef[P] $ps = [P->new, 3];', '3]', IS.format('an element of this ArrayRef[P]', 'P', 'an Int', ''))
r('typed-variable-item', "A typed variable's type is known as it compiles (D379).", 'my Str $s = "x";\nmy ArrayRef[Int] $r = [$s];', '$s]', IS.format('an element of this ArrayRef[Int]', 'Int', 'a Str', STR_HINT))
# ---- as an element's type (D379)
# (`my ArrayRef[Int] @rows` is 25b-i's t/9432.)
r('value-type', 'No type inside a type yet: a value is no typed reference (D379).', 'sub f(HashRef[Str] @rest) { return 1; }', 'HashRef', 'HashRef[Str] as the type of an element: no type inside a type yet (D379); HashRef alone says each is a reference to a hash')

# --------------------------------------------------------------- FAULT
GIVEN = 'type: {} is {}, and was given {}'
STORED = 'type: {} {} {} was given {}'
def EA(t, given): return STORED.format('an element of', t, 'array', given)
def HV(t, given): return STORED.format('a value of', t, 'hash', given)
NO_ARRAY = 'an ArrayRef whose array has no type'
NO_HASH = 'a HashRef whose hash has no type'
P = 'the parameter $xs of total'

f('untyped-array', 'A container with no stamp does not go in; a copy written there does (D377).', TOTAL + 'my @plain = (1, 2);\nsay total([@plain]);\nsay total(\\@plain);', '3\n', 'say total(\\@plain)', GIVEN.format(P, 'ArrayRef[Int]', NO_ARRAY))
f('through-a-variable', 'A [ ... ] not written at the typed place is made with no stamp (D377).', TOTAL + 'my $x = [1, 2];\nsay "before";\nmy ArrayRef[Int] $r = $x;\nsay "after";', 'before\n', 'my ArrayRef[Int] $r', GIVEN.format('$r', 'ArrayRef[Int]', NO_ARRAY))
f('int-as-num', 'An Int array is no ArrayRef[Num], as the program runs too (D377).', 'sub pass($x) { return $x; }\nmy Int @a = (1);\nmy ArrayRef[Int] $ok = pass(\\@a);\nsay scalar(@$ok);\nmy ArrayRef[Num] $r = pass(\\@a);\nsay "after";', '1\n', 'my ArrayRef[Num] $r', GIVEN.format('$r', 'ArrayRef[Num]', 'an ArrayRef[Int]'))
f('num-as-int', 'Nor a Num array an ArrayRef[Int] (D377).', TOTAL + 'sub pass($x) { return $x; }\nmy Num @n = (1, 2);\nsay "before";\nsay total(pass(\\@n));', 'before\n', 'say total(pass', GIVEN.format(P, 'ArrayRef[Int]', 'an ArrayRef[Num]'))
f('class-below', 'A Square array is no ArrayRef[Shape] (D377).', CLASS + 'class Shape { }\nclass Square :isa(Shape) { }\nsub pass($x) { return $x; }\nmy Square @sq = (Square->new);\nmy Shape @sh = (Square->new);\nmy ArrayRef[Shape] $ok = pass(\\@sh);\nsay scalar(@$ok);\nmy ArrayRef[Shape] $r = pass(\\@sq);\nsay "after";', '1\n', 'my ArrayRef[Shape] $r', GIVEN.format('$r', 'ArrayRef[Shape]', 'an ArrayRef[Square]'))
f('role-for-class', "A role's stamp is no class's, though every element be of both (D377).", CLASS + 'role R { }\nclass C :does(R) { }\nsub pass($x) { return $x; }\nmy C @cs = (C->new);\nsay "before";\nmy ArrayRef[R] $r = pass(\\@cs);\nsay "after";', 'before\n', 'my ArrayRef[R] $r', GIVEN.format('$r', 'ArrayRef[R]', 'an ArrayRef[C]'))
f('hash-untyped', 'A hash with no stamp (D377).', 'sub labels(HashRef[Str] $of) { return scalar(keys %$of); }\nmy %plain = (a => "b");\nsay labels({ map { ($_ => $plain{$_}) } sort keys %plain });\nsay labels(\\%plain);', '1\n', 'say labels(\\%plain)', GIVEN.format('the parameter $of of labels', 'HashRef[Str]', NO_HASH))
f('hash-other-type', "A hash's stamp is its values' type, exactly (D377).", 'sub pass($x) { return $x; }\nmy Int %h = (a => 1);\nsay "before";\nmy HashRef[Str] $r = pass(\\%h);\nsay "after";', 'before\n', 'my HashRef[Str] $r', GIVEN.format('$r', 'HashRef[Str]', 'a HashRef[Int]'))
f('array-for-hash', 'An array is no hash.', 'sub pass($x) { return $x; }\nmy Int @a;\nsay "before";\nmy HashRef[Int] $r = pass(\\@a);\nsay "after";', 'before\n', 'my HashRef[Int] $r', GIVEN.format('$r', 'HashRef[Int]', 'an ArrayRef[Int]'))
f('not-a-reference', 'What is no reference.', TOTAL + 'my $s = "x";\nsay "before";\nsay total($s);', 'before\n', 'say total($s)', GIVEN.format(P, 'ArrayRef[Int]', 'a Str'))
f('undef', 'Undef is no reference, but in a Maybe of one (D366).', TOTAL + 'my $u;\nmy Maybe[ArrayRef[Int]] $m = $u;\nsay defined($m) ? "set" : "undef";\nsay total($u);', 'undef\n', 'say total($u)', GIVEN.format(P, 'ArrayRef[Int]', 'undef'))
f('maybe-untyped', 'A Maybe of a typed reference asks the stamp of what is not undef (D377).', 'my $x = [1];\nsay "before";\nmy Maybe[ArrayRef[Int]] $m = $x;\nsay "after";', 'before\n', 'my Maybe[ArrayRef[Int]] $m', GIVEN.format('$m', 'Maybe[ArrayRef[Int]]', NO_ARRAY))
f('copy-element', 'A copy written at a typed place: each element is tested as it is stored (D377).', TOTAL + 'my @plain = (1, "two");\nsay "before";\nsay total([@plain]);', 'before\n', 'say total([@plain])', EA('an Int', 'a Str'))
f('num-item', 'A Num among Ints is the runtime\'s to test, as a Num into an Int is (D368, D377).', 'my ArrayRef[Num] $ok = [1, 2.5];\nsay "@$ok";\nmy ArrayRef[Int] $r = [1, 2.5];\nsay "after";', '1 2.5\n', 'my ArrayRef[Int] $r', EA('an Int', 'a Num'))
f('map-element', 'What a map gives is tested as it is stored (D377, D379).', 'my @words = ("a", "b");\nmy ArrayRef[Str] $ok = [map { uc($_) } @words];\nsay "@$ok";\nmy ArrayRef[Int] $r = [map { uc($_) } @words];\nsay "after";', 'A B\n', 'my ArrayRef[Int] $r', EA('an Int', 'a Str'))
f('hash-copy-value', 'A hash copied at a typed place: each value is tested (D377).', 'my %plain = (a => 1, b => [2]);\nsay "before";\nmy HashRef[Int] $h = { map { ($_ => $plain{$_}) } sort keys %plain };\nsay "after";', 'before\n', 'my HashRef[Int] $h', HV('an Int', 'an ArrayRef'))
f('stored-later', 'A store through a typed reference is held to the stamp its container was made with (D374, D377).', 'my ArrayRef[Int] $r = [1];\nmy $v = "x";\npush @$r, 2;\nsay "@$r";\npush @$r, $v;\nsay "after";', '1 2\n', 'push @$r, $v', EA('an Int', 'a Str'))
f('stored-later-hash', 'And a hash made at a typed place (D374, D377).', 'my HashRef[Bool] $on = {};\nmy $v = 1;\n$on->{a} = true;\nsay $on->{a} ? "on" : "off";\n$on->{b} = $v;\nsay "after";', 'on\n', '$on->{b} = $v', HV('a Bool', 'an Int'))
f('returned-untyped', 'What a sub returns is held to its stamp (D377).', 'sub wrap($x) returns ArrayRef[Int] {\n    return $x;\n}\nmy Int @a = (1);\nsay scalar(@{ wrap(\\@a) });\nmy $w = wrap([1]);\nsay "after";', '1\n', 'return $x', 'type: wrap returns ArrayRef[Int], and gave back an ArrayRef whose array has no type')
f('argv', '@ARGV has no stamp (D377).', 'say "before";\nmy ArrayRef[Str] $args = \\@ARGV;\nsay "after";', 'before\n', 'my ArrayRef[Str] $args', GIVEN.format('$args', 'ArrayRef[Str]', NO_ARRAY))
f('env', '%ENV has no stamp (D377).', 'say "before";\nmy HashRef[Str] $env = \\%ENV;\nsay "after";', 'before\n', 'my HashRef[Str] $env', GIVEN.format('$env', 'HashRef[Str]', NO_HASH))
f('representation', 'An instance of a class with a representation has no stamp (D377).', CLASS + 'class Stack :repr(ARRAY) { }\nsub pass($x) { return $x; }\nmy ArrayRef $plain = Stack->new;\nsay "before";\nmy ArrayRef[Int] $r = pass(Stack->new);\nsay "after";', 'before\n', 'my ArrayRef[Int] $r', GIVEN.format('$r', 'ArrayRef[Int]', 'an object of Stack'))
f('through-ternary', 'A [ ... ] through ?: is not written at the typed place, and has no stamp (D377, D382).', 'my $c = 1;\nsay "before";\nmy ArrayRef[Int] $r = $c ? [1] : [2];\nsay "after";', 'before\n', 'my ArrayRef[Int] $r', GIVEN.format('$r', 'ArrayRef[Int]', NO_ARRAY))
f('method-argument', 'A method\'s parameter is tested in the method; through a receiver with no type, a [ ... ] in its call is at no typed place the compiler knows (D382, D386).', CLASS + 'class Bag {\n    method count(ArrayRef[Int] $xs) { return scalar(@$xs); }\n}\nmy ArrayRef[Int] $r = [1, 2];\nmy $bag = Bag->new;\nsay $bag->count($r);\nsay $bag->count([1, 2]);', '2\n', 'say $bag->count([1, 2])', GIVEN.format('the parameter $xs of Bag->count', 'ArrayRef[Int]', NO_ARRAY))
f('new-argument', 'Nor is one among the pairs of __CLASS__->new, whose class is found as the program runs; of NAME->new it is, since 25c (D382, D386).', CLASS + 'class Bag {\n    field ArrayRef[Int] $items :param;\n    method count() { return scalar(@$items); }\n    method twin() { return __CLASS__->new(items => [1, 2]); }\n}\nmy Int @a = (1);\nmy $bag = Bag->new(items => \\@a);\nsay $bag->count;\n$bag->twin;\nsay "after";', '1\n', 'field ArrayRef[Int] $items', GIVEN.format('the field $items of Bag', 'ArrayRef[Int]', NO_ARRAY))
f('made-through', 'A store through an undef Maybe of a typed reference makes a container with no stamp (T956, D377).', 'my Maybe[ArrayRef[Int]] $m;\nsay "before";\n$m->[0] = 1;\nsay "after";', 'before\n', '$m->[0] = 1', GIVEN.format('$m', 'Maybe[ArrayRef[Int]]', NO_ARRAY))
f('list-assignment', 'A [ ... ] in a list assigned is not written at a typed place (D377, D382).', 'say "before";\nmy (ArrayRef[Int] $a1, Int $n) = ([1], 2);\nsay "after";', 'before\n', 'my (ArrayRef[Int] $a1', GIVEN.format('$a1', 'ArrayRef[Int]', NO_ARRAY))
f('loop-variable', "A loop's typed variable is tested each time round (D377).", 'my Int @a = (1);\nmy @b = (2);\nfor my ArrayRef[Int] $row (\\@a, \\@b) {\n    say scalar(@$row);\n}', '1\n', 'for my ArrayRef[Int] $row', GIVEN.format('$row', 'ArrayRef[Int]', NO_ARRAY))


def write(first):
    assert len(SAME) <= 30 and len(REFUSED) <= 40
    n = first
    for name, why, body, kind in SAME:
        head = '' if kind == 'same' else f'# kind: {kind}\n'
        open(f't/{n}-types-of-{name}.pl', 'w', encoding='utf-8').write(f'{head}# {why}\nuse v5.42;\n{body}\n')
        n += 1
    n = first + 30
    for name, why, body, at, message, nth in REFUSED:
        program = f'# kind: refused\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-types-of-ref-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {message}\nexit: 1\n')
        n += 1
    n = first + 70
    for name, why, body, printed, at, message, nth in FAULT:
        program = f'# kind: fault\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-types-of-fault-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{printed}fault: {message} at {path}.pl line {line}.\nexit: 1\n')
        n += 1
    return n


if __name__ == '__main__':
    print(write(int(sys.argv[1])) - 1)
