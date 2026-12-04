# kind: fault
# The pairs of $class->new are as they were: a [ ... ] there has no stamp (D386).
use v5.42;
use experimental "class";
class Bag {
    field ArrayRef[Int] $items :param;
    sub empty($class) { return $class->new(items => []); }
}
say "before";
Bag->empty;
say "after";
