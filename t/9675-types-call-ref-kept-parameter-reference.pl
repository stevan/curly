# kind: refused
# And a reference to another container (D385, T968).
use v5.42;
use experimental "class";
class A { method m(ArrayRef[Int] $xs) { return 1; } }
class C :isa(A) { method m(ArrayRef[Num] $xs) { return 1; } }
