# kind: refused
# What is no object of the class (D378, D379).
use v5.42;
use experimental "class";
class P { }
my ArrayRef[P] $ps = [P->new, 3];
