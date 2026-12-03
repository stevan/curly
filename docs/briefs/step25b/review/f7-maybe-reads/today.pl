use v5.42;
# As built (25a): a Maybe[Int] reaching an Int is refused, not tested.
my Maybe[Int] $m = 1;
my Int $x = $m;
say $x;
