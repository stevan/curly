# kind: refused
# Held to a parent's role's method, and the class's own over it: it does not keep to the declaration (D385).
use v5.42;
use experimental "class";
role R { method m() returns Int { return 1; } }
class P :does(R) { }
class C :isa(P) { method m() returns Str { return "s"; } }
my R $o = C->new;
my Int $n = $o->m;
say $n + 1;
