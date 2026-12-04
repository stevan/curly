# kind: refused
# A writer gives back its object (D385).
use v5.42;
use experimental "class";
class A { method m() returns Int { return 1; } }
class C :isa(A) { field Int $v :writer(m) = 0; }
