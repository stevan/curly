# kind: fault
# An object of a class that does not do the role (D378).
use v5.42;
use experimental "class";
role R { }
class C :does(R) { }
class D { }
sub pass($o) { return $o; }
my R %rs = (c => C->new);
say scalar(%rs);
$rs{d} = pass(D->new);
say "after";
