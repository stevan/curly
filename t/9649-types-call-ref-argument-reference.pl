# kind: refused
# A reference whose own type cannot fit (D386, D379).
use v5.42;
use experimental "class";
class Bag { method add(ArrayRef[Int] $xs) { return 1; } }
my Bag $bag = Bag->new;
my Str @strs;
$bag->add(\@strs);
