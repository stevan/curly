use v5.42;
use experimental "class";
role Named { method name            ; method greet returns Str { my Str $n = $self->name; return "hi $n" } }
class Base { method name { return [1] } }
class P :isa(Base) :does(Named) { }
say ref P->new->name; say P->new->greet;
