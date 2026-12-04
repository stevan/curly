use v5.42;
use experimental "class";
class A { field Int $n :reader = 1; }
class B :isa(A) { method n { return "x" } }
my A $o = B->new;
my Int $k = $o->n;
say "k is $k";
