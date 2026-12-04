# kind: refused
# Held to a parent's method, and a role's over it, the class's block empty (T964): it does not keep to the declaration (D385).
use v5.42;
use experimental "class";
role R { method m() returns Str { return "s"; } }
class A { method m() returns Int { return 1; } }
class C :isa(A) :does(R) { }
my A $o = C->new;
my Int $n = $o->m;
say $n + 1;
