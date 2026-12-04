# Held to a role's role's method, and the role's own over it (T964): it keeps to the declaration (D385).
use v5.42;
use experimental "class";
role S { method m() returns Int { return 1; } }
role R :does(S) { method m() returns Int { return 7; } }
class C :does(R) { }
my S $o = C->new;
my Int $n = $o->m;
say $n + 1;
