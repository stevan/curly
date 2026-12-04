# kind: fault
# Nor is one among the pairs of new: the field is tested as the object is made, and the fault names the field (D377, D382).
use v5.42;
use experimental "class";
class Bag {
    field ArrayRef[Int] $items :param;
    method count() { return scalar(@$items); }
}
my Int @a = (1);
say Bag->new(items => \@a)->count;
Bag->new(items => [1, 2]);
say "after";
