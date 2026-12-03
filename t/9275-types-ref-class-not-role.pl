# kind: refused
# A class that does not do the role is not of it.
use v5.42;
use experimental "class";
role R { }
class A { }
my R $r = A->new;
