use v5.42;
use experimental "class";
# A reader over a typed method: the refusal says "write returns Int".
class A { method m() returns Int { return 1 } }
class B :isa(A) { field $m :reader = 2; }
say B->new->m;
