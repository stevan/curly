use v5.42;
use experimental "class";
role Named { method name            ; method greet returns Str { my Str $n = $self->name; return "hi $n" } }
class P :does(Named) { field $x :writer(name) = 1; }
say P->new->greet;
