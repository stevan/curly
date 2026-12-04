# kind: fault
# Nor is one among the pairs of __CLASS__->new, whose class is found as the program runs; of NAME->new it is, since 25c (D382, D386).
use v5.42;
use experimental "class";
class Bag {
    field ArrayRef[Int] $items :param;
    method count() { return scalar(@$items); }
    method twin() { return __CLASS__->new(items => [1, 2]); }
}
my Int @a = (1);
my $bag = Bag->new(items => \@a);
say $bag->count;
$bag->twin;
say "after";
