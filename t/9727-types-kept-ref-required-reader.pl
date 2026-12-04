# kind: refused
# Held to a role's requirement, and the class's reader that meets it (T966): it does not keep to the declaration (D385).
use v5.42;
use experimental "class";
role R { method m returns Int; }
class C :does(R) { field Str $m :reader = "s"; }
my R $o = C->new;
my Int $n = $o->m;
say $n + 1;
