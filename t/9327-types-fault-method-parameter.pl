# kind: fault
# A method's parameter is a sub's (T952).
use v5.42;
use experimental "class";
class Point {
    field Int $n :param;
    method add(Int $k) returns Int { return $n + $k; }
}
my $p = Point->new(n => 7);
say $p->add(1);
say $p->add(0.25);
