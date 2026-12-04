use v5.42;
use experimental "class";
# A //= added below: undef is refused by the receiver's type, and B would take it.
class A { method k(Int $x) { return "A $x" } }
class B :isa(A) { method k(Int $x //= 5) { return "B $x" } }
say B->new->k(undef);
my A $o = B->new;
say $o->k(undef);
