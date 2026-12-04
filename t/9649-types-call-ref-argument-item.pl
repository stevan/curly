# kind: refused
# A plain value in a [ ... ] at a method's typed parameter (D386, D379).
use v5.42;
use experimental "class";
class Bag { method add(ArrayRef[Int] $xs) { return 1; } }
my Bag $bag = Bag->new;
$bag->add([1, "two"]);
