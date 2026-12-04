# kind: refused
# A parent's field (D386).
use v5.42;
use experimental "class";
class A { field Num $w :param; }
class B :isa(A) { field $x :param = 0; }
my $p = B->new(x => 1, w => "wide");
