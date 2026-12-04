# Held to a role's requirement, and the class's reader that meets it (T966): it keeps to the declaration (D385).
use v5.42;
use experimental "class";
role R { method m returns Int; }
class C :does(R) { field Int $m :reader = 7; }
my R $o = C->new;
my Int $n = $o->m;
say $n + 1;
