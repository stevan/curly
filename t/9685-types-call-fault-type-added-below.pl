# kind: fault
# A type added below a declaration that has none is the method's own to test (D385).
use v5.42;
use experimental "class";
class A { method take($x) { return 1; } }
class B :isa(A) { method take(Int $x) { return 2; } }
my A $o = B->new;
my $v = "s";
say $o->take(5);
say $o->take($v);
