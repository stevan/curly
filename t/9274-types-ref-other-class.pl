# kind: refused
# One class is not another.
use v5.42;
use experimental "class";
class A { }
class B { }
my A $a1 = B->new;
