# kind: refused
# A reader of a field with no type has no returns, and the mend is the field's type (D385).
use v5.42;
use experimental "class";
class A { method m() returns Int { return 1; } }
class C :isa(A) { field $m :reader = 2; }
