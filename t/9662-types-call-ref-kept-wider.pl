# kind: refused
# A return may not be wider than the declared one (D385).
use v5.42;
use experimental "class";
class A { method m() returns Int { return 1; } }
class C :isa(A) { method m() returns Num { return 2; } }
