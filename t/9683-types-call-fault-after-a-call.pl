# kind: fault
# A [ ... ] after an argument that is a call is at no place the compiler knows (D386, D373).
use v5.42;
use experimental "class";
class Bag { method add(Str $label, ArrayRef[Int] $xs) returns Int { return scalar(@$xs); } }
my Bag $bag = Bag->new;
say $bag->add("a" . "b", [1, 2]);
say $bag->add(uc("ab"), [1, 2]);
