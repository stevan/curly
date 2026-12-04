#!/usr/bin/env python3
# Writes step 25b-i's golden tests (what is in a named container: D374 to
# D376, D378 to D380; T957 to T963) from three tables written by hand, as
# step 25a's are (docs/briefs/step25a-tests.py, whose words on each kind
# hold here). Nothing here asks the compiler.
#
#     python3 docs/briefs/step25b-tests.py 9400
#
# The numbers: SAME from the first, REFUSED from first + 30, FAULT from
# first + 60.
import sys

CLASS = 'use experimental "class";\n'
SAME, REFUSED, FAULT = [], [], []
def same(name, why, body, kind='same'):
    SAME.append((name, why, body, kind))
def r(name, why, body, at, message, nth=1):
    REFUSED.append((name, why, body, at, message, nth))
def f(name, why, body, printed, at, message, nth=1):
    FAULT.append((name, why, body, printed, at, message, nth))

# ---------------------------------------------------------------- SAME
same('arrays', 'A typed array: every way of storing in it, with values of its type (D374).', '''my Int @a = (1, 2, 3);
push @a, 4;
push @a, 5, 6;
unshift @a, 0;
$a[7] = 7;
splice(@a, 1, 1, 10, 11);
say "@a";
my Int @b = @a;
@b = reverse @b;
@b = sort { $a <=> $b } @b;
say "@b";
@b = ();
say scalar(@b);
@b = (1 .. 4);
@b = (@b, 5) x 2;
say "@b";
my ($first, Int @rest) = (1, 2, 3);
say "$first @rest";
my Num @n = (1, 2.5);
my Str @s = (1, 2.5, "three");
my Bool @flags = (true, false, 1 == 1);
say "@n|@s|", scalar(@flags);
$a[0]++;
$a[1] += 5;
$a[2] *= 2;
say "@a[0, 1, 2]";''')
same('hashes', 'A typed hash: its values are of the type, its keys strings (D374).', '''my Int %count;
$count{$_}++ for qw(a b a c a);
$count{d} = 4;
$count{d} += 1;
say join ",", map { "$_=$count{$_}" } sort keys %count;
my Str %name = (1 => "one", 2 => "two");
$name{3} = 3;
say join ",", map { "$_=$name{$_}" } sort keys %name;
my Int $gone = delete($count{d}) // 0;
say $gone, " ", exists $count{d} ? "there" : "gone";
my Int %copy = (z => 26);
%copy = ();
say scalar(%copy), " ", scalar(%count);
my Num %price = (apple => 1.5, pear => 2);
my Num $total = 0;
for my Num $p (sort { $a <=> $b } values %price) {
    $total += $p;
}
say $total;''')
same('undef-and-holes', 'An element of a typed container is of its type or undef: a hole, OP= of one that is not there, undef stored (D375, T957, T962).', '''my Int @seen;
$seen[$_]++ for (3, 1, 3);
say scalar(@seen), " ", join(",", map { $_ // 0 } @seen);
my Int @memo;
$memo[5] = 8;
$#memo = 7;
say scalar(@memo), " ", defined($memo[0]) ? "defined" : "undef";
my Bool @composite;
$composite[4] = true;
my @unset = grep { !$_ } @composite[2 .. 4];
say scalar(@unset);
my Int @a = (1, 2);
$a[0] = undef;
push @a, undef;
say scalar(@a), " ", defined($a[0]) ? "defined" : "undef";
sub risky { die "no\\n" }
my Int %count;
try { $count{k} += risky(); } catch ($e) { }
say exists $count{k} ? "k is there" : "k is not there", " and ", defined($count{k}) ? "defined" : "undef";
$count{k}++;
say $count{k};''')
same('reads', 'A read of an element is a Maybe[T]: written at a typed place it is tested there, and // makes a T of it (D376, T958).', '''my Int @a = (1, 2, 3);
my Str %h = (k => "v");
my Int $x = $a[0];
my Int $y = $a[9] // 0;
my Int $p = pop @a;
my Int $s = shift @a;
my Str $v = $h{k};
my Str $d = $h{zz} // "none";
my Str $gone = delete $h{k};
my Maybe[Int] $m = $a[9];
my Maybe[Int] $t = 1 ? $a[9] : 0;
my Int $o = $a[9] || 7;
say "$x $y $p $s $v $d $gone";
say defined($m) ? "m" : "no m", " ", defined($t) ? "t" : "no t", " $o";
sub first_of() returns Int {
    return $a[0];
}
sub get(Int $n) returns Int {
    return $n;
}
say first_of(), " ", get($a[0]);
my Int $sum = 0;
$sum += $a[0];
$sum += $_ for @a;
for my Int $n (@a) {
    $sum += $n;
}
say $sum;''')
same('through-a-reference', 'A reference to a typed container: what is stored through it is held to the stamp too, and what fits goes in (D374).', '''my Int @a = (1, 2);
my $r = \\@a;
push @$r, 3;
$r->[5] = 6;
unshift @$r, 0;
say scalar(@a), " ", join(",", map { $_ // "-" } @a);
my Str %h;
my $hr = \\%h;
$hr->{k} = "v";
$hr->{n} = 5;
say join ",", map { "$_=$h{$_}" } sort keys %h;
sub fill($list) {
    push @$list, 9;
    return scalar(@$list);
}
say fill(\\@a);
my @plain = @a;
push @plain, "anything";
say scalar(@plain), " ", scalar(@a);''')
same('objects', 'A class\'s and a role\'s name as an element\'s type: an object of it, of a class below it, or that does it (D378).', CLASS + '''role Named {
    method name { return "a " . ref($self); }
}
class Shape :does(Named) {
    method area { return 0; }
}
class Square :isa(Shape) {
    field $side :param;
    method area { return $side * $side; }
}
class Rock :does(Named) {
}
my Shape @shapes = (Shape->new, Square->new(side => 2));
push @shapes, Square->new(side => 3);
my Named %by_name = (rock => Rock->new);
$by_name{square} = $shapes[1];
say join " ", map { $_->area } @shapes;
say join ", ", map { $by_name{$_}->name } sort keys %by_name;
my Shape $first = $shapes[0];
for my Shape $s (@shapes) {
    say $s->name;
}
say $first->area;''')
same('parameters-and-fields', 'A typed slurpy parameter and a typed array or hash field (D374, D380).', CLASS + '''sub total(Int @rest) returns Int {
    my Int $t = 0;
    $t += $_ for @rest;
    return $t;
}
sub labels(Str $sep, Str %of) returns Str {
    return join $sep, map { "$_=$of{$_}" } sort keys %of;
}
my Int @some = (4, 5);
say total(), " ", total(1, 2, 3), " ", total(@some, 6);
say labels(";", a => "x", b => 2);
class Bag {
    field Int @items;
    field Str %names = (first => "one");
    field Num @weights = (1.5, 2);
    method add($v) { push @items, $v; return scalar(@items); }
    method name($k, $v) { $names{$k} = $v; return join ",", sort keys %names; }
    method heaviest returns Num { my Num $w = $weights[1]; return $w; }
}
my $bag = Bag->new;
say $bag->add(1), " ", $bag->add(2);
say $bag->name("second", "two");
say $bag->heaviest;
my $other = Bag->new;
say $other->add(7);''')
same('made-anew', 'A container made anew each time its scope is entered is stamped each time; a copy has no stamp; a container with a reference type holds references (D374, D379).', '''for my $pass (1, 2) {
    my Int @a;
    push @a, $pass, $pass * 2;
    my @copy = @a;
    push @copy, "x";
    say "@a | @copy";
}
sub make() {
    my Int @fresh = (1);
    return \\@fresh;
}
my $one = make();
my $two = make();
push @$one, 2;
say scalar(@$one), " ", scalar(@$two);
my ArrayRef @rows = ([1, 2], [3]);
$rows[2][0] = "anything";
push @{ $rows[0] }, "x";
say scalar(@rows), " ", scalar(@{ $rows[0] });
my HashRef %by;
$by{k}{deep} = 1;
my CodeRef @subs = (sub { 1 }, sub { 2 });
say join ",", sort keys %by;
say $subs[1]->();''')
same('before-its-my', 'A file\'s typed array reached by a named sub before its my: it is stamped already, and what fits goes in (T959).', '''f();
my Int @a;
say "after my: @a";
push @a, 2;
say "@a";
sub f {
    push @a, 1;
}''')
same('perl-has-it', 'my CLASS @a is Perl before it is erased, and means the same when what is stored is of the class (T963, D371\'s fifth check).', CLASS + '''class Point {
    field $x :param :reader;
}
my Point @ps = (Point->new(x => 1), Point->new(x => 2));
my Point %named = (origin => Point->new(x => 0));
say join ",", map { $_->x } @ps, $named{origin};''')

# ------------------------------------------------------------- REFUSED
IS = '{} is {}, and this is {}{} (D368)'
STR_HINT = ': a string is made a number by + 0, and a whole one by int(...)'
BOOL_HINT = ': the Bools are true and false, and what a comparison, ! or defined gives'
def MAYBE_HINT(t): return f': it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives {t}'
EL = 'an element of {}'

r('maybe-array', 'An element is of its type or undef already (D375).', 'my Maybe[Int] @a;', 'Maybe', 'my Maybe[...] @a: an element of a typed array is of its type or undef already (D375); write the type alone')
r('maybe-hash', 'A value is of its type or undef already (D375): refused, here by the lexer, to which a % after a closing bracket is the operator.', 'my Maybe[Str] %h;', '%h', "after the type Maybe comes the variable it is the type of, found '%'")
r('nested', 'No type inside a type yet (D379).', 'my ArrayRef[Int] @rows;', 'ArrayRef', 'ArrayRef[Int] as the type of an element: no type inside a type yet (D379); ArrayRef alone says each is a reference to an array')
r('unknown', 'An element\'s type is one of the types (D366).', 'my Dog @pack;', 'Dog', 'the type Dog: the types are Int, Num, Str, Bool, Any, Maybe[T], ArrayRef, HashRef, CodeRef, ArrayRef[T], HashRef[T], and the name of a class or a role of the program (D366), and no class or role is called Dog')
r('list-item', 'A plain value written where it cannot go (D379).', 'my Int @a = (1, "two");', '"two"', IS.format(EL.format('@a'), 'Int', 'a Str', STR_HINT))
r('one-item', 'A plain value written where it cannot go (D379).', 'my Bool @flags = 1;', '1;', IS.format(EL.format('@flags'), 'Bool', 'an Int', BOOL_HINT))
r('push', 'A plain value pushed where it cannot go (D379).', 'my Int @a;\npush @a, 1, "x";', '"x"', IS.format(EL.format('@a'), 'Int', 'a Str', STR_HINT))
r('unshift', 'A plain value unshifted where it cannot go (D379).', 'my Num @a;\nunshift @a, true;', 'true', IS.format(EL.format('@a'), 'Num', 'a Bool', ': a Bool is no Str and no Int here (D366); say which it is to be, ? 1 : 0'))
r('element', 'A plain value stored where it cannot go (D379).', 'my Int @a;\n$a[0] = "x";', '"x"', IS.format(EL.format('@a'), 'Int', 'a Str', STR_HINT))
r('element-of-typed-variable', 'A typed variable\'s type is known as it compiles (D379).', 'my Int @a;\nmy Str $s = "x";\n$a[0] = $s;', '$s;', IS.format(EL.format('@a'), 'Int', 'a Str', STR_HINT))
r('element-concat', '$a[0] .= e is $a[0] = $a[0] . e, a Str (T950).', 'my Int @a = (1);\n$a[0] .= "x";', '"x"', IS.format(EL.format('@a'), 'Int', 'a Str', STR_HINT))
r('element-subst', 's/// stores a string in its place (T955).', 'my Int @a = (1);\n$a[0] =~ s/1/2/;', 's/1', IS.format(EL.format('@a'), 'Int', 'a Str', STR_HINT))
r('hash-value', 'A plain value stored in a hash where it cannot go (D379).', 'my Int %h;\n$h{k} = "v";', '"v"', IS.format(EL.format('%h'), 'Int', 'a Str', STR_HINT))
r('hash-pairs', 'A hash\'s values are every second item of a written list (D379).', 'my Int %h = (a => 1, b => "two");', '"two"', IS.format(EL.format('%h'), 'Int', 'a Str', STR_HINT))
r('class-element', 'What is no object of the class (D378).', CLASS + 'class P { }\nmy P @ps;\npush @ps, 3;', '3;', IS.format(EL.format('@ps'), 'P', 'an Int', ''))
r('read-through-ternary', 'A read through ?: is a Maybe like any other (T958).', 'my Int @a = (1);\nmy $c = 1;\nmy Int $x = $c ? $a[5] : 0;', '=', IS.format('$x', 'Int', 'a Maybe[Int]', MAYBE_HINT('Int')), 3)
r('read-through-or', 'A read through || is a Maybe like any other (T958).', 'my Int @a = (1);\nmy Int $y = $a[5] || $a[6];', '=', IS.format('$y', 'Int', 'a Maybe[Int]', MAYBE_HINT('Int')), 2)
r('read-wrong-type', 'A read written at a typed place is still held to the type (D376).', 'my Int @a = (1);\nmy Bool $b1 = $a[0];', '=', IS.format('$b1', 'Bool', 'an Int', BOOL_HINT), 2)
r('delete-wrong-type', 'What delete gives is an element too (D376).', 'my Int %h = (a => 1);\nmy Bool $b1 = delete $h{a};', '=', IS.format('$b1', 'Bool', 'an Int', BOOL_HINT), 3)
r('read-returned', 'What a sub returns, read from a container of another type (D376).', 'my Str @s = ("a");\nsub f() returns Int {\n    return $s[0];\n}', '$s[0]', IS.format('what f returns', 'Int', 'a Str', STR_HINT))
r('read-passed', 'An element passed to a parameter of another type (D373, D376).', 'my Str @s = ("a");\nsub f(Int $n) {\n    return $n;\n}\nsay f($s[0]);', '$s[0]', IS.format('the parameter $n of f', 'Int', 'a Str', STR_HINT))
r('before-its-my', 'A named sub\'s store in a file\'s typed array is held like any other (T959).', 'f();\nmy Int @a;\nsub f {\n    push @a, "x";\n}', '"x"', IS.format(EL.format('@a'), 'Int', 'a Str', STR_HINT))
r('type-on-another-line', 'A type stands on the line of its variable, so that no comment is between them (D365, D371).', 'my Int    # the counts\n    @a = (1, 2);', '@a', 'the type Int on one line and @a on another: a type stands on the line of its variable (D365)')
r('or-of-reads', 'x || y is y when x is false, so undef comes only from the right (T958).', 'my Str @names = ("a");\nmy Str $n = $names[1] || $names[2];', '=', IS.format('$n', 'Str', 'a Maybe[Str]', MAYBE_HINT('Str')), 2)
r('loop-variable-array', 'A loop\'s variable is a scalar.', 'for my Int @a (1, 2) { }', '@a', "after the type Int comes the variable it is the type of, found '@a'")
r('nameless-slurpy', 'A type is of a variable: a slurpy parameter with no name has none (D374).', 'sub f(Int @) { return 1; }', 'Int', 'the type Int before a parameter with no name: a type is of a variable')
r('nameless-slurpy-hash', 'A type is of a variable: a slurpy hash with no name has none (D374).', 'sub f(Str %) { return 1; }', 'Str', 'the type Str before a parameter with no name: a type is of a variable')

# --------------------------------------------------------------- FAULT
STORED = 'type: {} {} {} was given {}'
def EA(t, given): return STORED.format('an element of', t, 'array', given)
def HV(t, given): return STORED.format('a value of', t, 'hash', given)
GIVEN = 'type: {} is {}, and was given {}'
f('push-any', 'A value of no known type is tested as it is stored (D374).', 'my Int @a;\nmy $s = "x";\npush @a, 1;\nsay "@a";\npush @a, $s;\nsay "after";', '1\n', 'push @a, $s', EA('an Int', 'a Str'))
f('through-a-reference', 'A store through a reference is held to the container\'s stamp (D374).', 'my Int @a = (1, 2, 3);\nmy $r = \\@a;\nsay "before";\npush @$r, "four";\nsay "@a";', 'before\n', 'push @$r', EA('an Int', 'a Str'))
f('in-a-sub', 'A sub handed the reference is held too, at its own line (D374).', 'sub add($list, $v) {\n    push @$list, $v;\n    return scalar(@$list);\n}\nmy Num @n = (1.5);\nsay add(\\@n, 2);\nsay add(\\@n, "three");', '2\n', 'push @$list', EA('a Num', 'a Str'))
f('element-store', 'An element stored (D374).', 'my Int @a = (1);\nmy $v = 2.5;\n$a[0] = 2;\nsay "@a";\n$a[1] = $v;\nsay "after";', '2\n', '$a[1] = $v', EA('an Int', 'a Num'))
f('assign-list', 'A whole list assigned: each value (D374).', 'my @from = (1, 2, "three");\nsay "before";\nmy Int @a = @from;\nsay "after";', 'before\n', 'my Int @a', EA('an Int', 'a Str'))
f('split', 'split gives strings (D379).', 'say "before";\nmy Int @n = split /,/, "1,2,3";\nsay "after";', 'before\n', 'my Int @n', EA('an Int', 'a Str'))
f('unshift', 'unshift (D374).', 'my Int @a = (1);\nmy @more = ("z");\nsay "before";\nunshift @a, @more;\nsay "after";', 'before\n', 'unshift @a', EA('an Int', 'a Str'))
f('splice', 'What splice puts in (D374).', 'my Int @a = (1, 2, 3);\nmy @x = ("s");\nsplice(@a, 1, 1, 8);\nsay "@a";\nsplice(@a, 0, 0, @x);\nsay "after";', '1 8 3\n', 'splice(@a, 0', EA('an Int', 'a Str'))
f('repeat', 'A list repeated (D374).', 'my @one = ("a");\nmy Str @s = (@one) x 2;\nsay "@s";\nmy Int @bad = (@one) x 2;\nsay "after";', 'a a\n', 'my Int @bad', EA('an Int', 'a Str'))
f('rest-of-a-list', 'An array last in a list assignment (D374).', 'my ($first, Int @rest) = (1, 2, 3);\nsay "$first @rest";\nmy ($head, Int @tail) = (1, 2, "x");\nsay "after";', '1 2 3\n', 'my ($head', EA('an Int', 'a Str'))
f('element-add', '$a[0] += e stores what the sum is (D374, T950).', 'my Int @a = (1);\nmy $half = 0.5;\n$a[0] += 1;\nsay "@a";\n$a[0] += $half;\nsay "after";', '2\n', '$a[0] += $half', EA('an Int', 'a Num'))
f('made-through', 'A store through an element that makes a container stores a reference there (T956, D374).', 'my ArrayRef @rows = ([1]);\n$rows[1][0] = 5;\nsay scalar(@rows);\nmy Int @grid;\n$grid[0][1] = 1;\nsay "after";', '2\n', '$grid[0][1]', EA('an Int', 'an ArrayRef'))
f('hash-store', 'A hash\'s value stored (D374).', 'my Int %h;\nmy $v = "s";\n$h{a} = 1;\nsay $h{a};\n$h{k} = $v;\nsay "after";', '1\n', '$h{k} = $v', HV('an Int', 'a Str'))
f('hash-assign', 'A hash assigned a list: each value (D374).', 'my @pairs = (a => 1, b => [2]);\nsay "before";\nmy Str %h = @pairs;\nsay "after";', 'before\n', 'my Str %h', HV('a Str', 'an ArrayRef'))
f('hash-through-a-reference', 'A hash through a reference (D374).', 'my Bool %on;\nmy $r = \\%on;\n$r->{a} = true;\nsay $on{a} ? "on" : "off";\n$r->{b} = 1;\nsay "after";', 'on\n', '$r->{b} = 1', HV('a Bool', 'an Int'))
f('class-element', 'What is no object of the class (D378).', CLASS + 'class P { }\nclass Q :isa(P) { }\nclass Other { }\nsub pass($o) { return $o; }\nmy P @ps = (P->new, Q->new);\nsay scalar(@ps);\npush @ps, pass(Other->new);\nsay "after";', '2\n', 'push @ps', EA('a P', 'an object of Other'))
f('role-element', 'An object of a class that does not do the role (D378).', CLASS + 'role R { }\nclass C :does(R) { }\nclass D { }\nsub pass($o) { return $o; }\nmy R %rs = (c => C->new);\nsay scalar(%rs);\n$rs{d} = pass(D->new);\nsay "after";', '1\n', '$rs{d}', HV('a R', 'an object of D'))
f('slurpy', 'A typed slurpy parameter is stamped and then filled; the fault names the call\'s line (D380).', 'sub total(Int @rest) {\n    return scalar(@rest);\n}\nmy @m = (1, "x");\nsay total(1, 2);\nsay total(@m);', '2\n', 'say total(@m)', EA('an Int', 'a Str'))
f('slurpy-hash', 'A typed slurpy hash (D380).', 'sub labels(Str %of) {\n    return join ",", sort keys %of;\n}\nsay labels(a => 1);\nsay labels(a => [1]);', 'a\n', 'say labels(a => [1])', HV('a Str', 'an ArrayRef'))
f('field', 'A typed array field, stamped as the object is made (D374).', CLASS + 'class Bag {\n    field Int @items;\n    method add($v) {\n        push @items, $v;\n        return scalar(@items);\n    }\n}\nmy $bag = Bag->new;\nsay $bag->add(1);\nsay $bag->add("x");', '1\n', 'push @items', EA('an Int', 'a Str'))
f('field-default', 'A typed field\'s default is held as it is stored (D374).', CLASS + 'sub words() { return ("a", "b"); }\nclass Bag {\n    field Int @items = main::words();\n}\nsay "before";\nBag->new;\nsay "after";', 'before\n', 'field Int @items', EA('an Int', 'a Str'))
f('read-nothing-there', 'A read written at a typed place faults when nothing is there (D376).', 'my Int @a = (1);\nmy Int $x = $a[0];\nsay $x;\nmy Int $y = $a[5];\nsay "after";', '1\n', 'my Int $y', GIVEN.format('$y', 'Int', 'undef'))
f('pop-nothing-there', 'pop of nothing is undef (D376).', 'my Int @a = (1);\nmy Int $p = pop @a;\nsay $p;\nmy Int $z = pop @a;\nsay "after";', '1\n', 'my Int $z', GIVEN.format('$z', 'Int', 'undef'))
f('hash-read-nothing-there', 'A key that is not there (D376).', 'my Str %h = (k => "v");\nmy Str $v = $h{k};\nsay $v;\nmy Str $w = $h{zz};\nsay "after";', 'v\n', 'my Str $w', GIVEN.format('$w', 'Str', 'undef'))
f('hole-read', 'A hole is undef, and no Int (D375, D376).', 'my Int @a;\n$a[2] = 5;\nsay scalar(@a);\nfor my Int $n (@a) {\n    say $n;\n}', '3\n', 'for my Int $n', GIVEN.format('$n', 'Int', 'undef'))
f('returned-nothing-there', 'A read returned from a sub with returns (D376).', 'my Int @a = (1);\nsub at(Int $i) returns Int {\n    return $a[$i];\n}\nsay at(0);\nsay at(3);', '1\n', 'return $a[$i]', 'type: at returns Int, and gave back undef')
f('role-not-an-object', 'What is no object does no role: a type\'s fault, in a type\'s words (D378).', CLASS + 'role Named { }\nclass Rock :does(Named) { }\nmy Named @n = (Rock->new);\nmy $s = "x";\nsay scalar(@n);\npush @n, $s;\nsay "after";', '1\n', 'push @n, $s', EA('a Named', 'a Str'))
f('slurpy-after-a-default', 'A typed slurpy parameter\'s fault names the call\'s line, a default before it having run (D380).', 'sub f($x //= 5,\n      Int @rest) {\n    return scalar(@rest);\n}\nmy $s = "s";\nsay f(1, 2);\nsay f(undef, $s);', '1\n', 'say f(undef', EA('an Int', 'a Str'))
f('before-its-my', 'A named sub\'s store before the my has run is held: the stamp is on as the block is made (T959).', 'f("x");\nmy Int @a;\nsay "after";\nsub f($v) {\n    push @a, $v;\n}', '', 'push @a, $v', EA('an Int', 'a Str'))
f('perl-has-it', 'my CLASS @a is Perl, and holds the array to nothing there (T963).', CLASS + 'class Point { }\nsub pass($o) { return $o; }\nsay "before";\nmy Point @ps = (pass("not a point"), pass(3));\nsay "ok @ps";', 'before\n', 'my Point @ps', EA('a Point', 'a Str'))


def write(first):
    assert len(SAME) <= 30 and len(REFUSED) <= 30
    n = first
    for name, why, body, kind in SAME:
        head = '' if kind == 'same' else f'# kind: {kind}\n'
        open(f't/{n}-types-in-{name}.pl', 'w', encoding='utf-8').write(f'{head}# {why}\nuse v5.42;\n{body}\n')
        n += 1
    n = first + 30
    for name, why, body, at, message, nth in REFUSED:
        program = f'# kind: refused\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-types-in-ref-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {message}\nexit: 1\n')
        n += 1
    n = first + 60
    for name, why, body, printed, at, message, nth in FAULT:
        program = f'# kind: fault\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-types-in-fault-{name}'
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
