# kind: refused
# Nor one an ADJUST writes (T973).
use v5.42;
use experimental "class";
my Maybe[Int] $m = 3;
class K { ADJUST { $m = undef; } }
if (defined $m) { K->new; my Int $n = $m; }
