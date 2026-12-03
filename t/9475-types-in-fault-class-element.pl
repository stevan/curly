# kind: fault
# What is no object of the class (D378).
use v5.42;
use experimental "class";
class P { }
class Q :isa(P) { }
class Other { }
sub pass($o) { return $o; }
my P @ps = (P->new, Q->new);
say scalar(@ps);
push @ps, pass(Other->new);
say "after";
