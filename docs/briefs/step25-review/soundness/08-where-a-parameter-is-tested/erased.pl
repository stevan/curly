use v5.42;
use experimental 'class';
sub f(    $n)             { return "f got $n"; }
my $g = \&f;
say $g->("str");
sub three(    $n,     $x,     $z = 0)             { return "n=$n x=$x z=$z"; }
my @e = ();
say three(@e, 2.5, 1.5);
class Point {
    field     $n :param;
    method n()             { return $n; }
    method add(    $k)             { return $n + $k; }
}
my @args = (n => "7.5");
my       $p = Point->new(@args);
say $p->n;
say $p->add(0.25);
