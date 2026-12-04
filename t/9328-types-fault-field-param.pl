# kind: fault
# A :param field is tested as the object is made (T952).
use v5.42;
use experimental "class";
class Point {
    field Int $n :param;
    method n { return $n; }
}
say Point->new(n => 7)->n;
my @args = (n => "7.5");
my $p = Point->new(@args);
say "after";
