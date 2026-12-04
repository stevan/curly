# kind: refused
# A parameter's type is the declaration's, exactly: a Maybe of another type is another (D385).
use v5.42;
use experimental "class";
class A { method m(Maybe[Int] $x) { return 1; } }
class C :isa(A) { method m(Maybe[Str] $x) { return 1; } }
