# kind: refused
# An override with no returns of a method that has one (D385).
use v5.42;
use experimental "class";
class A { method m() returns Int { return 1; } }
class C :isa(A) { method m() { return 2; } }
