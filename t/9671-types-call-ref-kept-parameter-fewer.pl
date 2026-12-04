# kind: refused
# A typed parameter's place in an override with no such parameter (D385).
use v5.42;
use experimental "class";
class A { method m(Int $x) returns Int { return $x; } }
class C :isa(A) { method m() returns Int { return 1; } }
