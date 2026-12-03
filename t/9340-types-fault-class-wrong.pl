# kind: fault
# A class's name is tested as isa tests it.
use v5.42;
use experimental "class";
class A { method hi { return "A"; } }
class B { }
sub pass($o) { return $o; }
my A $a1 = pass(A->new);
say $a1->hi;
my A $a2 = pass(B->new);
say "after";
