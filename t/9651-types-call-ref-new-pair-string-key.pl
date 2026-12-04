# kind: refused
# A key written as a string (D386).
use v5.42;
use experimental "class";
class P { field $a1 :param; field Int $n :param; }
my $p = P->new("a1", 1, 'n', true);
