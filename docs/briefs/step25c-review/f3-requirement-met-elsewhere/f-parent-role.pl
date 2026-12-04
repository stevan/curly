use v5.42;
use experimental "class";
role Named { method name            ; method greet returns Str { my Str $n = $self->name; return "hi $n" } }
role Giver { method name { return 2.5 } }
class Base :does(Giver) { }
class P :isa(Base) :does(Named) { }
say P->new->greet;
