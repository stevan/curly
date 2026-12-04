# kind: refused
# Nor a Maybe of it (D385).
use v5.42;
use experimental "class";
class A { method m() returns Int { return 1; } }
class C :isa(A) { method m() returns Maybe[Int] { return 2; } }
