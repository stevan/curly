# bench: micro
# sizes: 100000 200000 400000
# Objects (step 17a's classes): a constructor with fields, readers,
# methods that change a field, and a subclass's method.
use v5.42;
use experimental 'class';

class Point {
    field $x :param :reader;
    field $y :param :reader;
    method move ($dx, $dy) { $x += $dx; $y += $dy; return $self }
    method dist2 () { return $x * $x + $y * $y }
}
class Point3 :isa(Point) {
    field $z :param :reader = 0;
    method dist2 () { return $self->SUPER::dist2() + $z * $z }
}

my $n = 0 + (shift(@ARGV) // 1000);
my $sum = 0;
for my $i (1 .. $n) {
    my $p = $i % 2 ? Point->new(x => $i % 100, y => 3) : Point3->new(x => 1, y => 2, z => $i % 50);
    $p->move(1, -1)->move(2, 2);
    $sum = ($sum + $p->dist2 + $p->x) % 1000003;
}
say $sum;
