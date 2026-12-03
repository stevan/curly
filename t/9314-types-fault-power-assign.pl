# kind: fault
# $n **= 2 is a Num, 2 being a power of two (T950, D35).
use v5.42;
my Int $p = 2;
$p **= 2;
say "after";
