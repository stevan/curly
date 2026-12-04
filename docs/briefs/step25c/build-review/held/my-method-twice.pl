use v5.42;
use experimental "class";
# A role's my method beside the class's own of the name, with another type.
role R { method m() returns Int { return 1 } my method priv() returns Int { return 2 } method go() { my Int $k = $self->&priv; my Int $j = $self->m; return $k + $j } }
class C :does(R) { method m() returns Int { return 7 } my method priv() returns Str { return "p" } method mine() { my Str $s = $self->&priv; return $s } }
say C->new->go; say C->new->mine;
