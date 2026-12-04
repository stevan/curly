# kind: refused
# A defined number may be false: its truth says nothing of defined (D393).
use v5.42;
my Maybe[Int] $m = 0;
my Int $n = $m ? $m : 7;
