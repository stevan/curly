# kind: refused
# Held to a role's role's requirement, and the role's method that meets it: it does not keep to the declaration (D385).
use v5.42;
use experimental "class";
role S { method m returns Int; }
role R :does(S) { method m() returns Str { return "s"; } }
class C :does(R) { }
my S $o = C->new;
my Int $n = $o->m;
say $n + 1;
