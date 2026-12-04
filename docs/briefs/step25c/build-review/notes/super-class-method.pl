use v5.42;
use experimental "class";
# Not this step's (the compiler before it says the same): the refusal says
# perl dies, and perl runs it.
class A { sub make($class, Int $n, Str $s) { return "$n $s" } }
class B :isa(A) { method go() { return $self->SUPER::make(5, "x") } }
say B->new->go;
