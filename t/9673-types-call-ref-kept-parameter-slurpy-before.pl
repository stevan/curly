# kind: refused
# A slurpy parameter before a typed place is across it (D385).
use v5.42;
use experimental "class";
class A { method m($x, Num $y) { return $y; } }
class C :isa(A) { method m(@rest) { return 1; } }
