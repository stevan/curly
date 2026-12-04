use v5.42;
use experimental "class";
role Named { method name            ; method greet returns Str { my Str $n = $self->name; return "hi $n" } }
role Giver { method name { return {} } }
class P :does(Named, Giver) { }
say P->new->greet;
