# kind: refused
# A value among the pairs of new that cannot fit its field (D386).
use v5.42;
use experimental "class";
class P { field Int $n :param; }
my $p = P->new(n => "x");
