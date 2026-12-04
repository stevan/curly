# kind: fault
# A role's stamp is no class's, though every element be of both (D377).
use v5.42;
use experimental "class";
role R { }
class C :does(R) { }
sub pass($x) { return $x; }
my C @cs = (C->new);
say "before";
my ArrayRef[R] $r = pass(\@cs);
say "after";
