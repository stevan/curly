# kind: refused
# SUPER:: names one method (D383).
use v5.42;
use experimental "class";
class A { method m() returns Str { return "a"; } }
class B :isa(A) {
    method m() returns Int { my Int $n = $self->SUPER::m; return 1; }
}
