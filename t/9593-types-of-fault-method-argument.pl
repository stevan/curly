# kind: fault
# A method's parameter is tested in the method; through a receiver with no type, a [ ... ] in its call is at no typed place the compiler knows (D382, D386).
use v5.42;
use experimental "class";
class Bag {
    method count(ArrayRef[Int] $xs) { return scalar(@$xs); }
}
my ArrayRef[Int] $r = [1, 2];
my $bag = Bag->new;
say $bag->count($r);
say $bag->count([1, 2]);
