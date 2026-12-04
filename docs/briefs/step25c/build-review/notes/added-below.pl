use v5.42;
use experimental "class";
# "Types may be added below": a parameter the declaration above does not have
# is no typed place through the receiver's type, and the [ ... ] is made with none.
class A { method k(Int $x) { return "A $x" } }
class B :isa(A) { method k(Int $x, ArrayRef[Int] $ys = [0]) { return "B $x " . scalar(@$ys) } }
say B->new->k(1, [1, 2]);
my A $o = B->new;
say $o->k(1);
say $o->k(1, [1, 2]);
