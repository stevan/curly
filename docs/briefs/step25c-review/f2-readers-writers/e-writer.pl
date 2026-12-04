use v5.42;
use experimental "class";
class A { field Int $n :reader :writer = 1; method set_m(Int $v) returns Int { return $v } }
class B :isa(A) { field $m :writer = 2; method set_n($v) { return "not the object" } }
my A $o = B->new;
say ref $o->set_m(5);
say $o->set_n("str");
