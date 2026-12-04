# kind: refused
# A Maybe[Int] may be undef: // says what it is then.
use v5.42;
my Maybe[Int] $m = 3;
my Int $n = $m;
