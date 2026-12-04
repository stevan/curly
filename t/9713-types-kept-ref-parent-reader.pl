# kind: refused
# Held to a parent's method, and the class's reader over it: it does not keep to the declaration (D385).
use v5.42;
use experimental "class";
class A { method m() returns Int { return 1; } }
class C :isa(A) { field Str $m :reader = "s"; }
my A $o = C->new;
my Int $n = $o->m;
say $n + 1;
