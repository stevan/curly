# kind: refused
# Held to a method a parent got from a role, and the class's own over it (T964): it does not keep to the declaration (D385).
use v5.42;
use experimental "class";
role R { method m() returns Int { return 1; } }
class B :does(R) { }
class C :isa(B) { method m() returns Str { return "s"; } }
my B $o = C->new;
my Int $n = $o->m;
say $n + 1;
