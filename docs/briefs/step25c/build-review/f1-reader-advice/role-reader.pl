use v5.42;
use experimental "class";
# A role's reader under the role's own role: "write returns Int", of a field in a role.
role R0 { method m returns Int; method go() { my Int $n = $self->m; return $n } }
role Y :does(R0) { field $m :reader = 3; }
class C :does(Y) { }
say C->new->go;
