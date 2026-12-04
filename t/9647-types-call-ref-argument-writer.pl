# kind: refused
# A typed field's writer takes the field's type (D383, D386).
use v5.42;
use experimental "class";
class C { field Int $n :writer(set_n) = 0; }
my C $c = C->new;
$c->set_n("x");
