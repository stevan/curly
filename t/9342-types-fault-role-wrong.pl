# kind: fault
# A role's name is tested as does tests it.
use v5.42;
use experimental "class";
role R { }
class A :does(R) { }
class B { }
sub pass($o) { return $o; }
my R $r = pass(A->new);
say "one";
my R $s = pass(B->new);
say "after";
