# kind: refused
# Held to a role's requirement, and the class's method that meets it: it does not keep to the declaration (D385).
use v5.42;
use experimental "class";
role R { method m returns Int; }
class C :does(R) { method m() returns Str { return "s"; } }
my R $o = C->new;
my Int $n = $o->m;
say $n + 1;
