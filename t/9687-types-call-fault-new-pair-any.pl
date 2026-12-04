# kind: fault
# A value of no known type among the pairs of new is tested as the object is made (D386).
use v5.42;
use experimental "class";
class P {
    field Int $n :param :reader;
}
my $v = "x";
say P->new(n => 3)->n;
P->new(n => $v);
