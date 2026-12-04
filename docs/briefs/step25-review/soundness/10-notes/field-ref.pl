use v5.42;
use experimental 'class';
class Box {
    field $n :param;
    method r() { return \$n; }
    method n() { return $n; }
}
my $b1 = Box->new(n => 1);
my $r = $b1->r;
$$r = "str";
say $b1->n;
sub g($n) { my $q = \$n; $$q = "str"; return $n; }
say g(1);
