#!/usr/bin/env python3
# Writes step 25a's golden tests (gradual types on scalars, parameters,
# returns and fields; D365 to D372, T941 to T955) from three tables
# written by hand. Nothing here asks the compiler.
#
#   SAME     annotated programs perl referees through the erasure
#            (`curlyc --erase`, D371): `make oracle` writes each
#            .expected from perl, run on the erased file.
#   REFUSED  the program, the text the message points at (its column is
#            counted here, from the program's own text), and the message.
#   FAULT    the program, what it prints before a type stops it, the text
#            on the line the fault names, and the fault. perl, given the
#            erasure, carries on past each, which the oracle holds: what
#            the program printed is the start of what perl prints.
#
#     python3 docs/briefs/step25a-tests.py 9200
#
# The numbers: SAME from the first, REFUSED from first + 40, FAULT from
# first + 110.
import sys

CLASS = 'use experimental "class";\n'
SAME, REFUSED, FAULT = [], [], []
def same(name, why, body, kind='same', extra=''):
    SAME.append((name, why, body, kind, extra))
def r(name, why, body, at, message, nth=1):
    REFUSED.append((name, why, body, at, message, nth))
def f(name, why, body, printed, at, message, nth=1):
    FAULT.append((name, why, body, printed, at, message, nth))

# ---------------------------------------------------------------- SAME
same('scalars', 'Each type on a my, and a subtype where a wider one is wanted (D366).', '''my Int $i = 42;
my Num $x = 2.5;
my Num $whole = 7;
my Str $s = "abc";
my Str $n = 12;
my Bool $t = true;
my Bool $c = (1 < 2);
my Any $aa = undef;
my Any $bb = "anything";
say "$i $x $whole $s $n";
say $t ? "true" : "false";
say $c ? "true" : "false";
say defined($aa) ? "defined" : "undef";
say $bb;
$i = 43;
$x = $i;
$s = $x;
say "$i $x $s";''')
same('compound', 'OP= and ++ on a typed variable, each $v = $v OP e (T950).', '''my Int $n = 5;
$n++; ++$n; $n--; $n += 2; $n -= 1; $n *= 3; $n %= 16; $n <<= 2; $n |= 1; $n &= 63; $n ^= 2; $n >>= 1;
say $n;
my Num $x = 5;
$x /= 2; $x **= 2; $x++; $x += 0.5; $x -= 1;
say $x;
my Str $s = "a";
$s .= "b"; $s x= 2; $s ||= "z"; $s &&= "y"; $s //= "q";
say $s;
my Maybe[Int] $m;
$m //= 3;
$m += 1;
say $m;
my Maybe[Int] $u;
$u++;
say $u;
for (my Int $k = 0; $k < 3; $k++) {
    say $k;
}''')
same('maybe', 'Maybe[T] holds undef, and // makes a T of it (D369).', '''my Maybe[Int] $m;
my Maybe[Int] $five = 5;
my Maybe[Str] $s = undef;
say defined($m) ? "defined" : "undef";
my Int $aa = $m // 0;
my Int $bb = $five // 0;
my Int $c = $five // die "no five";
my Str $t = $s // "none";
say "$aa $bb $c $t";
$m = 7;
$m = undef;
$s = "now";
say defined($m) ? "defined" : "undef";
say $s;''')
same('signature', 'Types in a signature, a default, and returns (D365).', '''sub add(Int $aa, Int $bb = 10) returns Int {
    return $aa + $bb;
}
sub half(Num $x) returns Num {
    return $x / 2;
}
sub greet(Str $who, Str $how //= "Hello") returns Str {
    return "$how, $who";
}
sub first(Maybe[Str] $s, Any $else) returns Any {
    return $s // $else;
}
sub nothing() returns Maybe[Int] {
    return undef;
}
say add(1, 2);
say add(5);
say half(5);
say half(4);
say greet("you");
say greet("you", undef);
say greet(3, "Hi");
say first(undef, 9);
say first("s", 9);
say defined(nothing()) ? "defined" : "undef";
my @r = add(2, 2);
say scalar(@r), " @r";''')
same('call-after-a-list', 'An argument after a list reaches whichever parameter the list leaves it: nothing is held by its place (T952, D373).', '''sub two(Str $s, Int $n) returns Str {
    return "$s $n";
}
sub pair() { return ("b", 2); }
my @none = ();
my @one = ("c");
say two(@none, "a", 1);
say two(@one, 3);
say two(pair());''')
same('vivified', 'A store through an undef variable whose type holds the container made is as it was (T956).', '''my Maybe[ArrayRef] $list;
$list->[1] = "b";
push @$list, "c";
my Maybe[HashRef] $index;
$index->{k}{deep} = 1;
my ArrayRef $made = $list // [];
say scalar(@$made), " ", join(",", sort keys %$index);''')
same('returns-forms', 'returns after a name with no signature, on a sub with no name, and a last expression for the return (D365, T951).', '''sub seven returns Int {
    return 7;
}
sub last_expression(Int $n) returns Int {
    $n * 2;
}
my $f = sub (Int $n) returns Str {
    return "n=$n";
};
my $g = sub returns Int {
    return 3;
};
sub
    over_lines(Int $n)
    returns
    Int
{
    return $n + 1;
}
say seven();
say seven(1, 2);
say last_expression(4);
say $f->(2);
say $g->();
say over_lines(1);''')
same('fields', 'Typed fields: a :param, a default, a reader and a writer (D365, T952).', CLASS + '''class Counter {
    field Int $count :param :reader = 0;
    field Str $name :param;
    field Maybe[Int] $limit :param :reader :writer = undef;
    field Num $rate = 1.5;
    method bump returns Int {
        $count++;
        return $count;
    }
    method scaled(Num $by) returns Num {
        return $count * $by * $rate;
    }
    method name returns Str {
        return $name;
    }
}
my $c = Counter->new(name => "c");
say $c->bump;
say $c->bump;
say $c->count;
say $c->scaled(2);
say $c->name;
say defined($c->limit) ? "limit" : "no limit";
$c->set_limit(9);
say $c->limit;
my $d = Counter->new(name => "d", count => 40, limit => 2);
say $d->bump, " ", $d->limit;''')
same('class-types', 'A class\'s name is a type: an object of it, or of a subclass (D366).', CLASS + '''class Shape {
    field Str $name :param :reader;
    method area returns Num { return 0; }
}
class Square :isa(Shape) {
    field Num $side :param;
    method area returns Num { return $side * $side; }
}
sub describe(Shape $s) returns Str {
    return $s->name . " " . $s->area;
}
my Shape $aa = Shape->new(name => "blob");
my Square $bb = Square->new(name => "square", side => 3);
my Shape $c = $bb;
my Maybe[Shape] $none;
my Maybe[Shape] $some = $bb;
say describe($aa);
say describe($bb);
say describe($c);
say defined($none) ? "some" : "none";
say describe($some // $aa);''')
same('role-types', 'A role\'s name is a type: an object of a class that does it (D366).', CLASS + '''role Named {
    field Str $name :param;
    method name returns Str { return $name; }
}
role Loud :does(Named) {
    method shout returns Str { return uc($self->name); }
}
class Dog :does(Loud) {
}
class Puppy :isa(Dog) {
}
sub call(Named $n) returns Str {
    return $n->name;
}
sub yell(Loud $l) returns Str {
    return $l->shout;
}
my Named $d = Dog->new(name => "rex");
my Loud $p = Puppy->new(name => "pip");
say call($d);
say call($p);
say yell($p);''')
same('lists', 'A list of typed variables, and a typed loop variable (D365, T943).', '''my (Int $aa, Str $bb, Maybe[Int] $c) = (1, "two");
say "$aa $bb ", defined($c) ? "c" : "no c";
my @from = (3, 4);
my (Int $x, Int $y) = @from;
say $x + $y;
($x, $y) = ($y, $x);
say "$x $y";
my (Int $p, undef, Int $q) = (7, 8, 9);
say "$p $q";
for my Int $i (1 .. 3) {
    say $i * 2;
}
for my Str $s ("a", "b") {
    say uc($s);
}
my @mixed = (1, 2.5, "three");
foreach my Str $m (@mixed) {
    say "[$m]";
}
my Int $total = 0;
for my Int $k (@from) {
    $total += $k;
}
say $total;''')
same('closures', 'A closure reads and writes a typed variable by name (D370).', '''sub counter(Int $start) {
    my Int $n = $start;
    return sub { $n += 1; return $n; };
}
my $next = counter(10);
say $next->();
say $next->();
my Int $total = 0;
my $add = sub (Int $k) { $total += $k; };
$add->(2);
$add->(3);
say $total;
my @subs;
for my Int $i (1 .. 2) {
    push @subs, sub { return $i * 10; };
}
say $subs[0]->(), " ", $subs[1]->();''')
same('named-sub-reads', 'A named sub reads a typed variable of the file: tested there, since the sub may be called before the my has run (T942).', '''my Int $limit = 5;
my Str $unit = "kg";
sub over(Int $n) returns Bool {
    return $n > $limit;
}
sub shown(Int $n) returns Str {
    my Str $u = $unit;
    return "$n $u";
}
sub raise() {
    $limit += 1;
}
say over(5) ? "over" : "under";
raise();
say over(6) ? "over" : "under";
say shown(7);
say $limit;''')
same('not-reserved', 'The types\' names and returns are no reserved words: a sub, a method and a key may have them (T946).', CLASS + '''sub Int($x) { return int($x); }
sub Maybe($x) { return $x // "nothing"; }
sub returns($x) returns Str { return "returns $x"; }
class Box {
    method Str { return "a box"; }
    method returns { return "method"; }
}
my %h = (Int => 1, returns => 2, Maybe => 3);
say Int(3.7);
say Maybe(undef);
say returns(5);
say Box->new->Str, " ", Box->new->returns;
say $h{Int} + $h{returns} + $h{Maybe};''')
same('class-only-is-perl', 'A file whose only types are classes\' is Perl before it is erased, and means the same (D371\'s fifth check).', CLASS + '''class Point {
    field $x :param :reader;
}
my Point $p = Point->new(x => 3);
for my Point $q (Point->new(x => 4), Point->new(x => 5)) {
    say $q->x;
}
say $p->x;''')
same('repr', 'An instance with a representation is of its class, and what it is made of (D366, T954).', CLASS + '''class Stack :repr(ARRAY) {
    method top { return $self->[-1]; }
}
class Tally :repr(HASH) {
    method of($k) { return $self->{$k}; }
}
sub size(ArrayRef $aa) returns Int {
    return scalar(@$aa);
}
sub keys_of(HashRef $h) returns Int {
    return scalar(keys %$h);
}
my Stack $s = Stack->new(1, 2, 3);
my ArrayRef $aa = $s;
my Tally $t = Tally->new(x => 1);
my HashRef $h = $t;
say $s->top, " ", size($s), " ", size($aa), " ", size([1, 2]);
say $t->of("x"), " ", keys_of($t), " ", keys_of($h);''')
same('references', 'ArrayRef, HashRef and CodeRef say what a reference is, and nothing of what is in it (D366).', '''my @a = (1, 2);
my %h = (k => "v");
sub named() { return "named"; }
my ArrayRef $r = [3, 4, 5];
my ArrayRef $ra = \\@a;
my HashRef $s = { a => 1 };
my HashRef $rh = \\%h;
my CodeRef $c = sub { return "anon"; };
my CodeRef $n = \\&named;
my Maybe[CodeRef] $none;
sub apply(CodeRef $f, ArrayRef $list) returns ArrayRef {
    return [map { $f->($_) } @$list];
}
say scalar(@$r), " ", scalar(@$ra), " ", $s->{a}, " ", $rh->{k};
say $c->(), " ", $n->();
say defined($none) ? "code" : "no code";
my ArrayRef $doubled = apply(sub ($v) { $v * 2 }, $r);
say "@$doubled";''')
same('changers', 's///, tr, chomp, chop and substr of four on a Str, which each store a string (T949, T955).', '''my Str $s = "hello world\\n";
chomp($s);
$s =~ s/world/there/;
say $s;
$s =~ tr/a-z/A-Z/;
say $s;
chop($s);
say $s;
substr($s, 0, 1, "J");
say $s;
my Str $n = 512;
$n =~ s/5/7/;
say $n;
my Int $count = ($s =~ tr/L//);
say $count;
my Str $copy = ($s =~ s/J/H/r);
say "$copy $s";
my Int $k = 5;
chomp($k);
say $k + 1;''')
same('stops-at-line', 'A type over lines, and a comment after returns: erased, perl names the line the source has (T944).', '''sub pick(Int $n)
    returns    # one of the two
    Str
{
    return $n ? "one" : "none";
}
my Maybe[Int] $m = 3;
say pick($m // 0);
die "stopped";''', kind='dies')
same('rows-numbers', 'What the operators of numbers give, each held under CURLY_TYPE_CHECK_ALL (T947, T953).', '''my Int $i = 7; my Int $j = -3; my Int $big = 4611686018427387904; my Num $x = 2.5; my Num $w = 4.0;
my Str $d = "12"; my Bool $t = true; my Bool $f = false; my $any = "9";
{ my Int $r = $i + $j; say $r; }
{ my Int $r = $i - $big; say $r; }
{ my Int $r = $i * $j; say $r; }
{ my Int $r = $t + $t; say $r; }
{ my Int $r = $t * $i; say $r; }
{ my Int $r = -$i; say $r; }
{ my Int $r = -$t; say $r; }
{ my Int $r = -$f; say $r; }
{ my Int $r = +$i; say $r; }
{ my Num $r = $x + $i; say $r; }
{ my Num $r = $w + $i; say $r; }
{ my Num $r = $d + $i; say $r; }
{ my Num $r = $i / $j; say $r; }
{ my Num $r = $big / 2; say $r; }
{ my Num $r = $i ** 2; say $r; }
{ my Num $r = 2 ** 0.5; say $r; }
{ my Num $r = -$x; say $r; }
{ my Num $r = -$d; say $r; }
{ my Int $r = $i % $j; say $r; }
{ my Int $r = $x % 2; say $r; }
{ my Int $r = $d % 5; say $r; }
{ my Int $r = $any % 5; say $r; }
{ my Int $r = $i << 2; say $r; }
{ my Int $r = $i >> 1; say $r; }
{ my Int $r = $i & 3; say $r; }
{ my Int $r = $i | 8; say $r; }
{ my Int $r = $i ^ 5; say $r; }
{ my Int $r = ~$j; say $r; }
{ my Int $r = $x | 1; say $r; }
{ my Int $r = $d & 4; say $r; }
{ my Int $r = $i <=> $j; say $r; }
{ my Int $r = $x <=> $w; say $r; }
{ my Num $r = int($x); say $r; }
{ my Num $r = int(1e20); say $r; }
{ my Num $r = abs($j); say $r; }
{ my Num $r = abs(-1e19); say $r; }
{ my Num $r = sqrt($w); say $r; }
{ my Num $r = sin(0); say $r; }
{ my Num $r = cos(0); say $r; }
{ my Num $r = exp(0); say $r; }
{ my Num $r = log(1); say $r; }
{ my Num $r = atan2(0, 1); say $r; }
{ srand(1); my Num $r = rand(1); say $r < 1 ? "rand" : "no"; }
{ my Int $r = time; say $r > 0 ? "time" : "no"; }
{ my Int $r = hex("ff"); say $r; }
{ my Int $r = hex("7fffffff"); say $r; }
{ my Int $r = oct("0x1f"); say $r; }
{ my Int $r = oct("755"); say $r; }
{ my Int $r = int(10 / 2); say $r; }''')
same('rows-strings', 'What the operators and builtins of strings give, each held under CURLY_TYPE_CHECK_ALL (T948, T953).', '''my Int $i = 7; my Int $j = -3; my Num $x = 2.5; my Str $s = "abc"; my Str $d = "12";
my Bool $t = true; my Bool $f = false; my $any = "9";
my @a = (1, 2, 3); my %h = (k => 1);
{ my Str $r = $i . $j; say $r; }
{ my Str $r = $t . $f; say $r; }
{ my Str $r = $x . ""; say $r; }
{ my Str $r = $s x 2; say $r; }
{ my Str $r = $i x 2; say $r; }
{ my Str $r = $s x 0; say "[$r]"; }
{ my Str $r = "$i and $s"; say $r; }
{ my Str $r = "$t"; say $r; }
{ my Int $r = $s cmp $d; say $r; }
{ my Int $r = ord($s); say $r; }
{ my Int $r = ord(""); say $r; }
{ my Int $r = index($s, "c"); say $r; }
{ my Int $r = index($s, "z"); say $r; }
{ my Int $r = rindex($s, "b", 2); say $r; }
{ my Int $r = length($s); say $r; }
{ my Int $r = length($i); say $r; }
{ my Int $r = length($t); say $r; }
{ my Int $r = length($x); say $r; }
{ my Maybe[Int] $r = length($any); say $r; }
{ my Maybe[Int] $r = length($h{zz}); say defined($r) ? $r : "undef"; }
{ my Int $r = scalar(@a); say $r; }
{ my Int $r = $#a; say $r; }
{ my Int $r = scalar(%h); say $r; }
{ my Int $r = ($s =~ tr/a-b//); say $r; }
{ my Str $r = uc($s); say $r; }
{ my Str $r = lc($i); say $r; }
{ my Str $r = ucfirst($s); say $r; }
{ my Str $r = lcfirst($t); say $r; }
{ my Str $r = quotemeta($s); say $r; }
{ my Str $r = chr(65); say $r; }
{ my Str $r = join(",", @a); say $r; }
{ my Str $r = join(",", $i); say $r; }
{ my Str $r = sprintf("%d", $i); say $r; }
{ my Str $r = substr($s, 1); say $r; }
{ my Str $r = substr($s, 0, 2); say $r; }
{ my Str $r = substr($i, 0, 1); say $r; }
{ my Str $r = scalar reverse($s); say $r; }
{ my Str $r = scalar reverse($i); say $r; }
{ my Str $r = ref(\\@a); say $r; }
{ my Str $r = ref($i); say "[$r]"; }
{ my Str $r = ($s =~ tr/a/z/r); say $r; }
{ my Str $r = ($s =~ s/b/B/r); say $r; }
{ my Str $r = ($s =~ s/q/B/r); say $r; }
{ my Str $five = 5; my Str $r = ($five =~ s/q/B/r); say $r; }
{ my Int $n = 5; chomp($n); my Int $r = $n; say $r; }
{ my Maybe[Str] $r = <STDIN>; say defined($r) ? "line" : "undef"; }''')
same('rows-logic', 'What comparisons, the logical operators and the tests give, each held under CURLY_TYPE_CHECK_ALL (T953).', CLASS + '''class P { field $n :param = 1; method me returns Str { my Str $c = __CLASS__; return $c; } }
my Int $i = 7; my Int $j = -3; my Num $x = 2.5; my Str $s = "abc"; my Str $d = "12";
my Bool $t = true; my Bool $f = false; my $any = "9";
my @a = (1, 2, 3); my %h = (k => 1);
{ my Bool $r = $i < $j; say $r ? "t" : "f"; }
{ my Bool $r = $i >= $j; say $r ? "t" : "f"; }
{ my Bool $r = $i == $j; say $r ? "t" : "f"; }
{ my Bool $r = $i != $j; say $r ? "t" : "f"; }
{ my Bool $r = $s lt $d; say $r ? "t" : "f"; }
{ my Bool $r = $s ge $d; say $r ? "t" : "f"; }
{ my Bool $r = $s eq $d; say $r ? "t" : "f"; }
{ my Bool $r = $s ne $d; say $r ? "t" : "f"; }
{ my Bool $r = !$i; say $r ? "t" : "f"; }
{ my Bool $r = !$s; say $r ? "t" : "f"; }
{ my Bool $r = !!$any; say $r ? "t" : "f"; }
{ my Bool $r = (not $i); say $r ? "t" : "f"; }
{ my Bool $r = ($i xor $j); say $r ? "t" : "f"; }
{ my Bool $r = defined($any); say $r ? "t" : "f"; }
{ my Bool $r = exists $h{k}; say $r ? "t" : "f"; }
{ my Bool $r = exists $h{z}; say $r ? "t" : "f"; }
{ my Bool $r = ($s =~ /b/); say $r ? "t" : "f"; }
{ my Bool $r = ($s !~ /b/); say $r ? "t" : "f"; }
{ my $o = P->new; my Bool $r = $o isa P; say $r ? "t" : "f"; }
{ my Bool $r = +$t; say $r ? "t" : "f"; }
{ my Int $r = $i || 3; say $r; }
{ my Int $r = $i && $j; say $r; }
{ my Int $z = 0; my Int $r = $z && $j; say $r; }
{ my Int $z = 0; my Int $r = $z || $j; say $r; }
{ my Str $r = $s || $i; say $r; }
{ my Maybe[Int] $m = undef; my Int $r = $m // 5; say $r; }
{ my Maybe[Int] $m = 4; my Int $r = $m // 5; say $r; }
{ my Maybe[Int] $m = 6; my Int $r = $m // die "none"; say $r; }
{ my Maybe[Str] $m = undef; my Maybe[Str] $r = $m || undef; say defined($r) ? $r : "undef"; }
{ my Int $r = $t ? $i : $j; say $r; }
{ my Num $r = $t ? $i : $x; say $r; }
{ my Maybe[Int] $r = $f ? $i : undef; say defined($r) ? $r : "undef"; }
{ my Str $r = +$s; say $r; }
{ my Maybe[Str] $r = blessed(P->new); say $r; }
{ my Maybe[Str] $r = blessed($i); say defined($r) ? $r : "undef"; }
{ my Maybe[Str] $r = reftype(\\@a); say $r; }
{ my Maybe[Str] $r = reftype($s); say defined($r) ? $r : "undef"; }
{ my Maybe[Int] $r = refaddr($s); say defined($r) ? $r : "undef"; }
{ my Maybe[Int] $r = refaddr(\\@a); say defined($r) ? "addr" : "undef"; }
{ my P $r = P->new(n => 2); say ref($r); say $r->me; }''')
same('module', 'Types in a module, and its typed subs called from the file that uses it.', '''use Shape25;
say Shape25::area(3, 4);
say Shape25::label("box");
my Rect25 $r = Rect25->new(w => 2, h => 5);
say $r->area;''', extra='module')

same('blanks-in-brackets', "Blanks before and inside a type's brackets, on its one line: erased like any type, and read as one by the oracle (D365, D371).", '''my Maybe[ Int ] $m = 3;
my Maybe [Int] $n;
sub f(ArrayRef[ Int ] $xs) returns Maybe[ ArrayRef[Int] ] {
    return $xs;
}
my ArrayRef [ Int ] $r = [1, 2];
my $got = f($r);
say $m, " ", defined($n) ? "set" : "undef", " ", scalar(@$got);''')

MODULE = ('Shape25.pm', '''use v5.42;
package Shape25;
use experimental "class";
sub area(Num $w, Num $h) returns Num {
    return $w * $h;
}
sub label(Str $name) returns Str {
    my Str $made = "[" . $name . "]";
    return $made;
}
class Rect25 {
    field Num $w :param;
    field Num $h :param;
    method area returns Num { return $w * $h; }
}
''')

# ------------------------------------------------------------- REFUSED
IS = '{} is {}, and this is {}{} (D368)'
STR_HINT = ': a string is made a number by + 0, and a whole one by int(...)'
BOOL_HINT = ': the Bools are true and false, and what a comparison, ! or defined gives'
FROM_BOOL = ': a Bool is no Str and no Int here (D366); say which it is to be, ? 1 : 0'
def MAYBE_HINT(t): return f': it may be undef; EXPR // DEFAULT, or EXPR // die ..., gives {t}'
NAMES = 'the type {0}: the types are Int, Num, Str, Bool, Any, Maybe[T], ArrayRef, HashRef, CodeRef, ArrayRef[T], HashRef[T], and the name of a class or a role of the program (D366), and no class or role is called {0}'
BARE = 'my {0} ${1} with nothing assigned to it: it would be undef, which {2} {0} is not; give it a value, or declare it Maybe[{0}] (D369)'
CONTAINER = 'the type {} before {}: what is in an array or a hash has no type yet (step 25b, D372); a scalar has one'
REF = '\\{0}, which is {1}: a reference to a typed variable would let it be written unchecked (D370); a closure over it is fine, and so is a copy'
STORES = '{} of {}, which is {}: it stores a string there, whatever was there before (T955, D368)'

# ---- the names (D366)
r('unknown', 'No class or role of the program has the name.', 'my Foo $x = 1;', 'Foo', NAMES.format('Foo'))
r('unknown-lower-parameter', 'A type is the name of a class or a role when it is none of the nine.', 'sub f(Dog $d) { return 1; }', 'Dog', NAMES.format('Dog'))
r('maybe-alone', 'Maybe says a type may be undef, and takes the type.', 'my Maybe $x;', 'Maybe', 'Maybe takes the type it may be, Maybe[Int] (D366)')
r('maybe-maybe', 'One Maybe says it.', 'my Maybe[Maybe[Int]] $x;', 'Maybe[Int]', 'Maybe[Maybe[...]]: one Maybe says a value may be undef (D366)')
r('maybe-any', 'Any holds undef already.', 'my Maybe[Any] $x;', 'Maybe', 'Maybe[Any]: Any holds undef already (D366)')
r('arrayref-of', 'What is in a container waits for 25b (D372).', 'my ArrayRef[Int] $r = [1];', 'ArrayRef', None)   # in since 25b-ii (D377): its number is kept, and no test is written
r('class-of', 'Maybe, ArrayRef and HashRef alone take a type in brackets.', CLASS + 'class Box { }\nmy Box[Int] $bx = Box->new;', 'Box[', 'Box[...]: Maybe, ArrayRef and HashRef alone take a type in brackets (D366, D377)')
r('array', 'What is in a container waits for 25b (D372).', 'my Int @a = (1);', 'Int', None)   # in since 25b-i (D374): its number is kept, and no test is written
r('hash', 'What is in a container waits for 25b (D372).', 'my Str %h = (a => "b");', 'Str', None)   # in since 25b-i (D374): its number is kept, and no test is written
r('slurpy', 'What is in a container waits for 25b (D372).', 'sub f(Int @rest) { return 1; }', 'Int', None)   # in since 25b-i (D374): its number is kept, and no test is written
r('field-array', 'What is in a container waits for 25b (D372).', CLASS + 'class C { field Int @items; }', 'Int', None)   # in since 25b-i (D374): its number is kept, and no test is written
r('perl-list-form', 'perl\'s own list of typed variables, my CLASS (...), which runs under perl (T945); each variable has its type here.', CLASS + 'class Point { }\nmy Point ($a1, $b1) = (Point->new, Point->new);', '($a1', "my Point (...): perl's own list of typed variables; here each variable has its type before it, my (Point $a, Point $b) (D365, T945)")
r('nameless-parameter', 'A type is of a variable.', 'sub f(Int $) { return 1; }', 'Int', 'the type Int before a parameter with no name: a type is of a variable')
r('type-no-variable', 'After a type comes its variable.', 'my Int = 5;', '=', "after the type Int comes the variable it is the type of, found '='")
r('over-lines', 'A type is written on one line, so that no newline is inside what is erased (T944).', 'my Maybe[\n    Int] $m;', 'Maybe', 'the type Maybe[...] over more than one line: a type is written on one line, so that erased it leaves every line where it was (D365, T944)')
r('returns-no-type', 'After returns comes a type.', 'sub f() returns { return 1; }', '{', "after returns comes the type of what the sub gives back, found '{'")
r('class-named-int', 'A class is not named for a type (D366).', CLASS + 'class Int { }', 'Int', "class Int: Int is a type's name (D366), and my Int $x; would then be the class's to perl and the type's here (T946); choose another name")
r('role-named-str', 'A role is not named for a type (D366).', CLASS + 'role Str { }', 'Str', "role Str: Str is a type's name (D366), and my Str $x; would then be the role's to perl and the type's here (T946); choose another name")
r('package-named-maybe', 'A package is not named for a type: with one, perl takes my Maybe $x; as it stands (T946).', 'package Maybe {\n    sub f() { return 1; }\n}', 'Maybe', "package Maybe: Maybe is a type's name (D366), and with such a package perl takes my Maybe $x; as it stands (T946); choose another name")
# ---- undef (D369)
r('no-value', 'An Int does not hold undef.', 'my Int $n;', 'my', BARE.format('Int', 'n', 'an'))
r('no-value-list', 'Each of a list declared with nothing assigned is undef.', 'my (Str $a1, Int $b1);', '$a1', BARE.format('Str', 'a1', 'a'))
r('no-value-class', 'perl runs my CLASS $x; with no value, and here a class\'s name does not hold undef (T945).', CLASS + 'class Point { }\nmy Point $p;', 'my', BARE.format('Point', 'p', 'a'))
r('undef-assigned', 'undef is no Int.', 'my Int $n = undef;', '=', IS.format('$n', 'Int', 'undef', ''))
r('maybe-into', 'A Maybe[Int] may be undef: // says what it is then.', 'my Maybe[Int] $m = 3;\nmy Int $n = $m;', '=', IS.format('$n', 'Int', 'a Maybe[Int]', MAYBE_HINT('Int')), 2)
r('readline-into-str', 'A line read is undef at the end (T953).', 'my Str $line = <STDIN>;', '=', IS.format('$line', 'Str', 'a Maybe[Str]', MAYBE_HINT('Str')))
r('field-no-default', 'A field with no default and no :param is undef.', CLASS + 'class C {\n    field Int $n;\n}', 'field', 'the field $n of C is Int, and has no default and no :param: it would be undef (D369)')
# ---- what does not fit (D368)
r('str-into-int', 'A string is no Int, whatever it says (D367).', 'my Int $n = "42";', '=', IS.format('$n', 'Int', 'a Str', STR_HINT))
r('str-into-num', 'A string is no Num.', 'my Str $s = "1.5";\nmy Num $x = $s;', '=', IS.format('$x', 'Num', 'a Str', STR_HINT), 2)
r('int-into-bool', 'An Int is no Bool.', 'my Bool $ok = 1;', '=', IS.format('$ok', 'Bool', 'an Int', BOOL_HINT))
r('bool-into-str', 'A Bool is beside Str, not under it (D366).', 'my Str $s = (1 == 1);', '=', IS.format('$s', 'Str', 'a Bool', FROM_BOOL))
r('bool-into-int', 'A Bool is no Int, though it adds as one (D47).', 'my Int $n = !0;', '=', IS.format('$n', 'Int', 'a Bool', FROM_BOOL))
r('aref-into-href', 'One reference is not another.', 'my HashRef $h = [1];', '=', IS.format('$h', 'HashRef', 'an ArrayRef', ''))
r('code-into-aref', 'One reference is not another.', 'my ArrayRef $r = sub { 1 };', '=', IS.format('$r', 'ArrayRef', 'a CodeRef', ''))
r('parent-into-child', 'A class is under its parents, and not they under it.', CLASS + 'class A { }\nclass B :isa(A) { }\nmy B $b1 = A->new;', '=', IS.format('$b1', 'B', 'an A', ''))
r('other-class', 'One class is not another.', CLASS + 'class A { }\nclass B { }\nmy A $a1 = B->new;', '=', IS.format('$a1', 'A', 'a B', ''))
r('class-not-role', 'A class that does not do the role is not of it.', CLASS + 'role R { }\nclass A { }\nmy R $r = A->new;', '=', IS.format('$r', 'R', 'an A', ''))
r('object-into-aref', 'An object with no representation is no ArrayRef.', CLASS + 'class A { }\nmy ArrayRef $r = A->new;', '=', IS.format('$r', 'ArrayRef', 'an A', ''))
r('assigned-later', 'An assignment is held as a my is.', 'my Int $n = 1;\n$n = "two";', '=', IS.format('$n', 'Int', 'a Str', STR_HINT), 2)
r('in-a-closure', 'A closure\'s write is in the source, where the checker reads it (D370).', 'my Int $n = 1;\nmy $f = sub { $n = "two"; };', '=', IS.format('$n', 'Int', 'a Str', STR_HINT), 3)
r('ternary', 'A ? : is one arm or the other.', 'my Bool $c = true;\nmy Int $n = $c ? 1 : "one";', '=', IS.format('$n', 'Int', 'a Str', STR_HINT), 2)
r('list-literal', 'A written list of plain values is known as it compiles (T943).', 'my (Int $a1, Int $b1) = (1, "two");', '"two"', IS.format('$b1', 'Int', 'a Str', STR_HINT))
r('list-short', 'A written list too short leaves undef (T943).', 'my (Int $a1, Int $b1) = (1);', '=', IS.format('$b1', 'Int', 'undef', ''))
r('parameter-default', 'A default is held to its parameter\'s type.', 'sub f(Int $n = "none") { return $n; }', '"none"', IS.format('the parameter $n of f', 'Int', 'a Str', STR_HINT))
r('field-default', 'A default is held to its field\'s type.', CLASS + 'class C {\n    field Int $n = "none";\n}', '"none"', IS.format('the field $n of C', 'Int', 'a Str', STR_HINT))
r('length-any', 'length of what may be undef is a Maybe[Int] (T948).', 'my %h = (k => "abc");\nmy Int $u = length($h{zz});', '=', IS.format('$u', 'Int', 'a Maybe[Int]', MAYBE_HINT('Int')), 3)
# ---- every way a variable is written (T949, T950, T955)
r('concat-assign', '$n .= e is $n = $n . e, a Str (T950).', 'my Int $n = 5;\n$n .= "a";', '.=', IS.format('$n', 'Int', 'a Str', STR_HINT))
r('repeat-assign', '$n x= e is $n = $n x e, a Str (T950).', 'my Int $n = 5;\n$n x= 2;', 'x=', IS.format('$n', 'Int', 'a Str', STR_HINT))
r('or-assign', '$n ||= e is one or the other (T950).', 'my Int $n = 0;\n$n ||= "str";', '||=', IS.format('$n', 'Int', 'a Str', STR_HINT))
r('bool-step', '++ on a Bool leaves an Int (T949).', 'my Bool $t = true;\n$t++;', '++', IS.format('$t', 'Bool', 'an Int', BOOL_HINT))
r('bool-add', '+= on a Bool leaves an Int (T950).', 'my Bool $f = false;\n$f += 0;', '+=', IS.format('$f', 'Bool', 'an Int', BOOL_HINT))
r('chop-num', 'chop leaves a string (T949).', 'my Num $x = 0.05;\nchop($x);', 'chop', IS.format('$x', 'Num', 'a Str', STR_HINT))
r('substr-four', 'substr of four arguments leaves a string (T949).', 'my Int $n = 512;\nsubstr($n, 0, 1, "x");', 'substr', IS.format('$n', 'Int', 'a Str', STR_HINT))
r('open-typed', 'open stores a file handle (T949).', 'my Maybe[Int] $fh;\nopen($fh, "<", "/etc/hostname");', '$fh', IS.format('$fh', 'Maybe[Int]', 'a file handle', ''), 2)
r('subst-int', 's/// stores a string in its place (T955).', 'my Int $n = 512;\n$n =~ s/5/7/;', 's/5', STORES.format('s///', '$n', 'Int'))
r('trans-num', 'A changing tr stores a string in its place (T955).', 'my Num $q = 0.5;\n$q =~ tr/5/0/;', 'tr/5', STORES.format('tr', '$q', 'Num'))
r('subst-assigned', 's/// after a bracketed assignment stores in the same place.', 'my Int $n = 5;\n($n = 512) =~ s/5/7/;', 's/5', STORES.format('s///', '$n', 'Int'))
# ---- a call (D373)
r('call-argument', 'A call by name is held to the sub\'s types where it is written, when each argument is one plain value (D373).', 'sub f(Int $x) {\n    return $x;\n}\nsay f("three");', '"three"', IS.format('the parameter $x of f', 'Int', 'a Str', STR_HINT))
r('call-argument-second', 'The second argument, the first being one value.', 'sub f(Int $x, Bool $loud) {\n    return $x;\n}\nmy Int $n = 1;\nsay f($n + 1, 0);', '0);', IS.format('the parameter $loud of f', 'Bool', 'an Int', BOOL_HINT))
r('call-argument-maybe', 'A Maybe[Int] is no Int where a call is written either.', 'sub f(Int $x) {\n    return $x;\n}\nmy Maybe[Int] $m = 1;\nsay f($m);', '$m);', IS.format('the parameter $x of f', 'Int', 'a Maybe[Int]', MAYBE_HINT('Int')))
r('call-result', 'A call has the type its sub returns.', 'sub f() returns Str {\n    return "s";\n}\nmy Int $n = f();', '= f', IS.format('$n', 'Int', 'a Str', STR_HINT))
# ---- references (D370, T954)
r('ref-my', 'A reference would let untyped code write the variable.', 'my Int $n = 5;\nmy $r = \\$n;', '\\$n', REF.format('$n', 'Int'))
r('ref-parameter', 'A parameter is written through as a my is (T954).', 'sub g(Int $n) {\n    my $q = \\$n;\n    return $q;\n}', '\\$n', REF.format('$n', 'Int'))
r('ref-field', 'A field is written through as a my is (T954).', CLASS + 'class Box {\n    field Int $n :param;\n    method r { return \\$n; }\n}', '\\$n', REF.format('$n', 'Int'))
# ---- returns (T943, T951)
r('return-alone', 'return; is undef to one caller and nothing to another (T951).', 'sub f() returns Int {\n    return;\n}', 'return;', 'return; in f, which returns Int: it gives undef where one value is wanted and nothing where a list is (T951); a sub with returns gives one value, return undef; in a Maybe')
r('return-type', 'A return is held to the type.', 'sub f() returns Int {\n    return "one";\n}', '"one"', IS.format('what f returns', 'Int', 'a Str', STR_HINT))
r('return-last', 'A last statement that is an expression is a return of it (T951).', 'sub f() returns Int {\n    my $s = 1;\n    "str";\n}', '"str"', IS.format('what f returns', 'Int', 'a Str', STR_HINT))
r('return-list', 'A sub with returns gives one value (T951).', 'sub f() returns Int {\n    return (1, 2);\n}', '(1, 2)', 'f returns Int, one value, and this is a list (D368): where a list is wanted perl gives back every value of it')
r('return-array', 'A sub with returns gives one value (T943).', 'sub f() returns Int {\n    my @l = (1, 2);\n    return @l;\n}', '@l;', 'f returns Int, one value, and this is a list (D368): where a list is wanted perl gives back every value of it')
r('return-method', 'A method\'s return is held as a sub\'s.', CLASS + 'class C {\n    method m returns Str {\n        return [1];\n    }\n}', '[1]', IS.format('what C->m returns', 'Str', 'an ArrayRef', ''))
r('return-anon', 'A sub with no name is held as a named one.', 'my $f = sub () returns Bool {\n    return 0;\n};', '0;', IS.format('what an anonymous sub returns', 'Bool', 'an Int', BOOL_HINT))

# --------------------------------------------------------------- FAULT
GIVEN = 'type: {} is {}, and was given {}'
BACK = 'type: {} returns {}, and gave back {}'
f('any-into-int', 'A variable with no annotation is Any: tested as it runs (D368).', 'my $u = "x";\nsay "before";\nmy Int $n = $u;\nsay "after $n";', 'before\n', 'my Int $n', GIVEN.format('$n', 'Int', 'a Str'))
f('num-into-int', '/ gives a Num, whatever its value: tested, and a Num is no Int (D367, T947).', 'say "before";\nmy Int $n = 10 / 2;\nsay "after $n";', 'before\n', 'my Int $n', GIVEN.format('$n', 'Int', 'a Num'))
f('int-past-the-ints', 'int gives a Num past the Ints (T947).', 'my Num $big = 1e20;\nsay "before";\nmy Int $n = int($big);\nsay "after";', 'before\n', 'my Int $n', GIVEN.format('$n', 'Int', 'a Num'))
f('divide-assign', '$n /= 1 is $n = $n / 1, a Num (T950).', 'my Int $q = 6;\nsay $q;\n$q /= 2;\nsay "after";', '6\n', '$q /= 2', GIVEN.format('$q', 'Int', 'a Num'))
f('power-assign', '$n **= 2 is a Num, 2 being a power of two (T950, D35).', 'my Int $p = 2;\n$p **= 2;\nsay "after";', '', '$p **= 2', GIVEN.format('$p', 'Int', 'a Num'))
f('element-into-str', 'An element is Any.', 'my @a = (1, [2]);\nmy Str $s = $a[0];\nsay $s;\nmy Str $t = $a[1];\nsay "after";', '1\n', 'my Str $t', GIVEN.format('$t', 'Str', 'an ArrayRef'))
f('undef-into-int', 'An element that is not there is undef.', 'my %h = (k => 1);\nmy Int $n = $h{k};\nsay $n;\nmy Int $m = $h{zz};\nsay "after";', '1\n', 'my Int $m', GIVEN.format('$m', 'Int', 'undef'))
f('length-of-undef', 'length of undef is undef (T948).', 'my %h = (k => "abc");\nmy $n = length($h{k});\nsay $n;\nmy $any = length($h{zz});\nmy Int $u = $any;\nsay "after";', '3\n', 'my Int $u', GIVEN.format('$u', 'Int', 'undef'))
f('subst-miss', 's/// gives the count, or false when nothing matched (T955).', 'my $s = "a,b";\nmy Int $c = ($s =~ s/,/;/g);\nsay $c;\nmy Int $d = ($s =~ s/x/y/);\nsay "after";', '1\n', 'my Int $d', GIVEN.format('$d', 'Int', 'a Bool'))
f('list-short', 'A list assignment with too few values stores undef (T943).', 'my @one = (1);\nsay "before";\nmy (Int $p, Int $q) = @one;\nsay "after";', 'before\n', 'my (Int $p', GIVEN.format('$q', 'Int', 'undef'))
f('list-swap-short', 'A list assignment to variables declared before (T943).', 'my Int $x = 1;\nmy Int $y = 2;\nmy @seven = (7);\n($x, $y) = @seven;\nsay "after";', '', '($x, $y)', GIVEN.format('$y', 'Int', 'undef'))
f('list-from-call', 'What a call gives a list assignment is known as it runs (T943).', 'sub pair() { return (1, "two"); }\nmy (Int $a1, Int $b1) = pair();\nsay "after";', '', 'my (Int $a1', GIVEN.format('$b1', 'Int', 'a Str'))
f('loop-variable', 'A typed loop variable is tested each time round (T943).', 'for my Int $i (1, 2, "three") {\n    say $i;\n}\nsay "after";', '1\n2\n', 'for my Int', GIVEN.format('$i', 'Int', 'a Str'))
f('parameter', 'A parameter is tested in the sub, and the fault names the call\'s line (T952).', 'sub f(Int $n) returns Str {\n    return "f got $n";\n}\nmy $v = "str";\nsay f(1);\nsay f($v);\nsay "after";', 'f got 1\n', 'say f($v)', GIVEN.format('the parameter $n of f', 'Int', 'a Str'))
f('parameter-through-reference', 'A call through a reference is tested as any is (T952).', 'sub f(Int $n) returns Str {\n    return "f got $n";\n}\nmy $g = \\&f;\nsay $g->(2);\nsay $g->("str");', 'f got 2\n', 'say $g->("str")', GIVEN.format('the parameter $n of f', 'Int', 'a Str'))
f('parameter-shifted', 'An empty array among the arguments moves the rest along (T952).', 'sub three(Int $n, Num $x, Num $z = 0) returns Str {\n    return "n=$n x=$x z=$z";\n}\nmy @e = ();\nsay three(1, 2.5);\nsay three(@e, 2.5, 1.5);', 'n=1 x=2.5 z=0\n', 'say three(@e', GIVEN.format('the parameter $n of three', 'Int', 'a Num'))
f('parameter-after-default', 'A parameter after one whose default ran: the fault still names the call\'s line.', 'sub two(Str $s = "d", Int $n = 3.5) {\n    return "$s $n";\n}\nsay two("a", 1);\nsay two();', 'a 1\n', 'say two();', GIVEN.format('the parameter $n of two', 'Int', 'a Num'))
f('method-parameter', 'A method\'s parameter is a sub\'s (T952).', CLASS + 'class Point {\n    field Int $n :param;\n    method add(Int $k) returns Int { return $n + $k; }\n}\nmy $p = Point->new(n => 7);\nsay $p->add(1);\nsay $p->add(0.25);', '8\n', 'say $p->add(0.25)', GIVEN.format('the parameter $k of Point->add', 'Int', 'a Num'))
f('field-param', 'A :param field is tested as the object is made (T952).', CLASS + 'class Point {\n    field Int $n :param;\n    method n { return $n; }\n}\nsay Point->new(n => 7)->n;\nmy @args = (n => "7.5");\nmy $p = Point->new(@args);\nsay "after";', '7\n', 'field Int $n', GIVEN.format('the field $n of Point', 'Int', 'a Str'))
f('field-default', 'A field\'s default is tested as the object is made.', CLASS + 'my $start = "zero";\nclass Counter {\n    field Int $n = main::main_start();\n}\nsub main_start() { return 0.5; }\nsay "before";\nCounter->new;\nsay "after";', 'before\n', 'field Int $n', GIVEN.format('the field $n of Counter', 'Int', 'a Num'))
f('field-writer', 'A writer stores what it is given, and the field is tested.', CLASS + 'class Box {\n    field Int $n :param :writer :reader;\n}\nmy $b1 = Box->new(n => 1);\n$b1->set_n(2);\nsay $b1->n;\n$b1->set_n("three");\nsay "after";', '2\n', 'field Int $n', GIVEN.format('$n', 'Int', 'a Str'))
f('field-in-method', 'A method\'s write to a field is tested where it is.', CLASS + 'class Box {\n    field Int $n = 0;\n    method put($v) {\n        $n = $v;\n        return $n;\n    }\n}\nmy $b1 = Box->new;\nsay $b1->put(4);\n$b1->put([]);\nsay "after";', '4\n', '$n = $v', GIVEN.format('$n', 'Int', 'an ArrayRef'))
f('returns', 'What a sub gives back is tested at its way out (T951).', 'sub f($x) returns Int {\n    return $x;\n}\nsay f(1);\nsay f("s");', '1\n', 'return $x', BACK.format('f', 'Int', 'a Str'))
f('returns-last-expression', 'A last expression is a return (T951).', 'sub f($x) returns Int {\n    $x;\n}\nsay f(1);\nsay f(1.5);', '1\n', '    $x;', BACK.format('f', 'Int', 'a Num'))
f('returns-two', 'A sub with returns gives one value, wherever it is called (T943).', 'sub pair() { return (1, 2); }\nsub one() returns Int {\n    return pair();\n}\nsay "before";\nmy @r = one();\nsay "after";', 'before\n', 'return pair()', 'type: one returns Int, one value, and gave back 2')
f('returns-none', 'A sub with returns gives one value, and not none (T951).', 'sub none() { return; }\nsub one() returns Int {\n    return none();\n}\nsay "before";\nmy @r = one();\nsay "after";', 'before\n', 'return none()', 'type: one returns Int, and gave back nothing')
f('returns-empty-body', 'An empty body gives undef (T951).', 'sub empty() returns Int { }\nsay "before";\nmy $x = empty();\nsay "after";', 'before\n', 'my $x = empty()', BACK.format('empty', 'Int', 'undef'))
f('returns-in-list', 'In a list assignment too (T943).', 'sub h($v) returns Int {\n    return $v;\n}\nmy ($p) = h(7);\nsay $p;\nmy ($q) = h("x");\nsay "after";', '7\n', 'return $v', BACK.format('h', 'Int', 'a Str'))
f('before-the-my', 'A named sub called before a file\'s my has run reads undef (T942).', 'my $first = peek();\nmy Int $n = 5;\nsub peek() returns Int {\n    return $n;\n}\nsay "after";', '', 'return $n', BACK.format('peek', 'Int', 'undef'))
f('before-the-my-into', 'The same, into a typed variable of the sub\'s own (T942).', 'first();\nmy Int $n = 5;\nsay "after";\nsub first() {\n    my Int $m = $n;\n    say $m;\n}', '', 'my Int $m', GIVEN.format('$m', 'Int', 'undef'))
f('class-wrong', 'A class\'s name is tested as isa tests it.', CLASS + 'class A { method hi { return "A"; } }\nclass B { }\nsub pass($o) { return $o; }\nmy A $a1 = pass(A->new);\nsay $a1->hi;\nmy A $a2 = pass(B->new);\nsay "after";', 'A\n', 'my A $a2', GIVEN.format('$a2', 'A', 'an object of B'))
f('class-not-an-object', 'What is no object is of no class (T945).', CLASS + 'class Point { }\nsub make() { return 7; }\nsay "before";\nmy Point $p = make();\nsay "carried on: $p";', 'before\n', 'my Point $p', GIVEN.format('$p', 'Point', 'an Int'))
f('role-wrong', 'A role\'s name is tested as does tests it.', CLASS + 'role R { }\nclass A :does(R) { }\nclass B { }\nsub pass($o) { return $o; }\nmy R $r = pass(A->new);\nsay "one";\nmy R $s = pass(B->new);\nsay "after";', 'one\n', 'my R $s', GIVEN.format('$s', 'R', 'an object of B'))
f('maybe-class', 'A Maybe of a class holds undef, and nothing else that is no object of it.', CLASS + 'class A { }\nsub pass($o) { return $o; }\nmy Maybe[A] $a1 = pass(undef);\nsay defined($a1) ? "a" : "undef";\nmy Maybe[A] $a2 = pass("A");\nsay "after";', 'undef\n', 'my Maybe[A] $a2', GIVEN.format('$a2', 'Maybe[A]', 'a Str'))
f('aref-wrong', 'One reference is not another.', 'sub pass($o) { return $o; }\nmy ArrayRef $one = pass([1]);\nsay scalar(@$one);\nmy ArrayRef $two = pass({});\nsay "after";', '1\n', 'my ArrayRef $two', GIVEN.format('$two', 'ArrayRef', 'a HashRef'))
f('code-wrong', 'A string is no CodeRef.', 'sub pass($o) { return $o; }\nmy CodeRef $c = pass(sub { 3 });\nsay $c->();\nmy CodeRef $d = pass("f");\nsay "after";', '3\n', 'my CodeRef $d', GIVEN.format('$d', 'CodeRef', 'a Str'))
f('closure-writes', 'A closure\'s write of an Any is tested where it is.', 'my Int $total = 0;\nmy $add = sub ($k) { $total = $k; };\n$add->(2);\nsay $total;\n$add->("x");\nsay "after";', '2\n', 'my $add', GIVEN.format('$total', 'Int', 'a Str'))
f('and-gives-right', '&& gives one operand or the other, not a Bool (T953).', 'my Bool $t = true;\nmy Bool $f = false;\nmy Bool $r = $f && 5;\nsay $r ? "t" : "f";\nmy Bool $q = $t && 5;\nsay "after";', 'f\n', 'my Bool $q', GIVEN.format('$q', 'Bool', 'an Int'))
f('orelse-gives-right', '// gives its right side when the left is undef (T953).', 'my Maybe[Int] $m;\nmy Maybe[Int] $four = 4;\nmy Maybe[Int] $r = $four // 2.5;\nsay $r;\nmy Maybe[Int] $q = $m // 2.5;\nsay "after";', '4\n', 'my Maybe[Int] $q', GIVEN.format('$q', 'Maybe[Int]', 'a Num'))
f('vivified-element', 'A store through an undef variable makes a container in it, which a Maybe[Int] does not hold (T956).', 'my Maybe[Int] $m;\nsay "before";\n$m->[0] = 1;\nsay "after";', 'before\n', '$m->[0]', GIVEN.format('$m', 'Maybe[Int]', 'an ArrayRef'))
f('vivified-push', 'push through an undef variable makes an array in it (T956).', 'my Maybe[HashRef] $m;\nsay "before";\npush @$m, 1;\nsay "after";', 'before\n', 'push @$m', GIVEN.format('$m', 'Maybe[HashRef]', 'an ArrayRef'))
f('vivified-scalar', 'A store to the scalar through an undef variable makes a reference in it (T956).', 'my Maybe[Str] $m;\nsay "before";\n$$m = 5;\nsay "after";', 'before\n', '$$m = 5', GIVEN.format('$m', 'Maybe[Str]', 'a reference to a scalar'))
f('vivified-field', 'A field is written through as a variable is (T956).', CLASS + 'class Box {\n    field Maybe[Str] $label :param = undef;\n    method touch { $label->{k} = 1; return 1; }\n}\nmy $box = Box->new;\nsay "before";\n$box->touch;\nsay "after";', 'before\n', 'method touch', GIVEN.format('$label', 'Maybe[Str]', 'a HashRef'))
f('role-not-an-object', 'What is no object does no role: a type\'s fault, in a type\'s words.', CLASS + 'role Named { }\nmy $s = "x";\nsay "before";\nmy Named $x = $s;\nsay "after";', 'before\n', 'my Named $x', GIVEN.format('$x', 'Named', 'a Str'))
f('add-assign-any', '$n += e with e Any is a Num at most (T950).', 'my Int $n = 1;\nmy $half = 0.5;\n$n += 1;\nsay $n;\n$n += $half;\nsay "after";', '2\n', '$n += $half', GIVEN.format('$n', 'Int', 'a Num'))


def number(first):
    return first, first + 40, first + 110

def write(first):
    s0, r0, f0 = number(first)
    assert len(SAME) <= 40 and len(REFUSED) <= 70
    n = s0
    for name, why, body, kind, extra in SAME:
        path = f't/{n}-types-{name}'
        inc = ''
        if extra == 'module':
            import os
            lib = f'{path}.lib'
            os.makedirs(lib, exist_ok=True)
            open(f'{lib}/{MODULE[0]}', 'w', encoding='utf-8').write(MODULE[1])
            inc = f'# inc: {lib}\n'
        head = '' if kind == 'same' else f'# kind: {kind}\n'
        open(path + '.pl', 'w', encoding='utf-8').write(f'{head}{inc}# {why}\nuse v5.42;\n{body}\n')
        n += 1
    n = r0
    for name, why, body, at, message, nth in REFUSED:
        if message is None:
            n += 1
            continue
        program = f'# kind: refused\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-types-ref-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {message}\nexit: 1\n')
        n += 1
    n = f0
    for name, why, body, printed, at, message, nth in FAULT:
        program = f'# kind: fault\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-types-fault-{name}'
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
