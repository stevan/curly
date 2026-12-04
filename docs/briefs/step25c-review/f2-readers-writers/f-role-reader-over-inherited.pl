use v5.42;
use experimental "class";
class A { method name returns Int { return 1 } }
role R { field $name :reader = "x"; }
class B :isa(A) :does(R) { }
my A $o = B->new;
my Int $k = $o->name;
say "k is $k";
