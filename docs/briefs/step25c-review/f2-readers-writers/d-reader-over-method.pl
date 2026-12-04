use v5.42;
use experimental "class";
class A { method n returns Int { return 1 } }
class B :isa(A) { field $n :reader = "x"; }
my A $o = B->new;
my Int $k = $o->n;
say "k is $k";
