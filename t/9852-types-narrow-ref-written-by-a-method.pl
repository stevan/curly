# kind: refused
# Nor one a method writes (T973).
use v5.42;
use experimental "class";
my Maybe[Int] $m = 3;
class K { method clear() { $m = undef; return 1; } }
if (defined $m) { K->new->clear; my Int $n = $m; }
