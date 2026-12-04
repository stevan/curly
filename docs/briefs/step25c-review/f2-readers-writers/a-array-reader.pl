use v5.42;
use experimental "class";
class Bag { field Int @xs :reader; ADJUST { $xs[2] = 7 } }
my Bag $b1 = Bag->new;
for my Int $x ($b1->xs) { say "x is $x" }
