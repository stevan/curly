use v5.42;
use experimental 'class';
sub f(Int $n) returns Str { return "f got $n"; }
my $g = \&f;
say $g->("str");
sub three(Int $n, Num $x, Num $z = 0) returns Str { return "n=$n x=$x z=$z"; }
my @e = ();
say three(@e, 2.5, 1.5);
class Point {
    field Int $n :param;
    method n() returns Int { return $n; }
    method add(Int $k) returns Int { return $n + $k; }
}
my @args = (n => "7.5");
my Point $p = Point->new(@args);
say $p->n;
say $p->add(0.25);
