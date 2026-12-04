use v5.42;
use experimental "class";
role Named { method name            ; }
class P :does(Named) { method name { "p" } }
say P->new->name;
