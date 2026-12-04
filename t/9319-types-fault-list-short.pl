# kind: fault
# A list assignment with too few values stores undef (T943).
use v5.42;
my @one = (1);
say "before";
my (Int $p, Int $q) = @one;
say "after";
