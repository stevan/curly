# kind: fault
# A typed array field, stamped as the object is made (D374).
use v5.42;
use experimental "class";
class Bag {
    field Int @items;
    method add($v) {
        push @items, $v;
        return scalar(@items);
    }
}
my $bag = Bag->new;
say $bag->add(1);
say $bag->add("x");
