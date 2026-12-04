use v5.42;
use experimental "class";
role Named { method name            ; method greet returns Str { my Str $n = $self->name; return "hi $n" } }
class P :does(Named) { field Str @name :reader; ADJUST { @name = ("a", "b") } }
say P->new->greet;
