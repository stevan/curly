# kind: refused
# What is no object of the class (D378).
use v5.42;
use experimental "class";
class P { }
my P @ps;
push @ps, 3;
