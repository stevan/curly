use v5.42;
use experimental "class";
class A { method k(Int $x, ArrayRef[Int] $ys) { return scalar @$ys } }
class B :isa(A) { method k($x, @rest) { push @{ $rest[0] }, "s"; return "@{ $rest[0] }" } }
class C :isa(A) { method k { return "C" } }
my $o = B->new;
say $o->k(1, [2]);
say C->new->k(1, [2]);
