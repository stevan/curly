# kind: refused
# A reference's type is exact here as anywhere (D385, D377).
use v5.42;
use experimental "class";
class A { method m() returns ArrayRef[Num] { return []; } }
class C :isa(A) { method m() returns ArrayRef[Int] { return []; } }
