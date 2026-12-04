# kind: refused
# Held to a role's requirement, and a parent's method that meets it (T966): it does not keep to the declaration (D385).
use v5.42;
use experimental "class";
role R { method m returns Int; }
class P { method m() returns Str { return "s"; } }
class C :isa(P) :does(R) { }
my R $o = C->new;
my Int $n = $o->m;
say $n + 1;
