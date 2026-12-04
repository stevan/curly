# kind: refused
# Held to a parent's reader, and the class's method over it (T965): it does not keep to the declaration (D385).
use v5.42;
use experimental "class";
class A { field Int $m :reader = 1; }
class C :isa(A) { method m() returns Str { return "s"; } }
my A $o = C->new;
my Int $n = $o->m;
say $n + 1;
