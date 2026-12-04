# kind: refused
# A typed field's writer takes the field's type, and so does a method over it (D385).
use v5.42;
use experimental "class";
class A { field Int $v :writer(set) = 0; }
class C :isa(A) { method set($x) { return $self; } }
