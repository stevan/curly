# kind: refused
# Each typed position is held, a free one before it or not (D385).
use v5.42;
use experimental "class";
class A { method m($x, Num $y) { return $y; } }
class C :isa(A) { method m(Int $x, Int $y) { return $y; } }
