# Held to a parent's method, and a role's reader over it: it keeps to the declaration (D385).
use v5.42;
use experimental "class";
role R { field Int $m :reader = 7; }
class A { method m() returns Int { return 1; } }
class C :isa(A) :does(R) { }
my A $o = C->new;
my Int $n = $o->m;
say $n + 1;
