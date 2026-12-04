use v5.42;
use experimental "class";
role R { method m returns Int { return 1 } method twice { my Int $x = $self->m; return $x . $x } }
role R2 :does(R) { method m returns Str { return "x" } }
class C :does(R2) { }
say C->new->twice;
