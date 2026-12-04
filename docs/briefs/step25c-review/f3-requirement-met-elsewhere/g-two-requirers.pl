use v5.42;
use experimental "class";
role N1 { method name            ; }
role N2 { method name            ; }
class P :does(N1, N2) { method name { 1 } }
say P->new->name;
