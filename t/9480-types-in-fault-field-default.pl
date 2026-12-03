# kind: fault
# A typed field's default is held as it is stored (D374).
use v5.42;
use experimental "class";
sub words() { return ("a", "b"); }
class Bag {
    field Int @items = main::words();
}
say "before";
Bag->new;
say "after";
