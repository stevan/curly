# Held to a role's role's requirement, and the role's method that meets it: it keeps to the declaration (D385).
use v5.42;
use experimental "class";
role S { method m returns Int; }
role R :does(S) { method m() returns Int { return 7; } }
class C :does(R) { }
my S $o = C->new;
my Int $n = $o->m;
say $n + 1;
