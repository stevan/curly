# kind: fault
# A list assignment to variables declared before (T943).
use v5.42;
my Int $x = 1;
my Int $y = 2;
my @seven = (7);
($x, $y) = @seven;
say "after";
