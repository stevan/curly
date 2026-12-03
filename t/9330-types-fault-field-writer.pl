# kind: fault
# A writer stores what it is given, and the field is tested.
use v5.42;
use experimental "class";
class Box {
    field Int $n :param :writer :reader;
}
my $b1 = Box->new(n => 1);
$b1->set_n(2);
say $b1->n;
$b1->set_n("three");
say "after";
