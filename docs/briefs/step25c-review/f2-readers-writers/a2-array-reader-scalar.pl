use v5.42;
use experimental "class";
class Bag { field Int @xs :reader; ADJUST { $xs[0] = 7 } }
my Bag $b1 = Bag->new;
my Int $n = $b1->xs;
say "n is $n";
