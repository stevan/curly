# kind: fault
# D322: perl runs out of memory here; the language faults, without i + 1 overflowing.
use v5.42;
my @a = (1, 2);
$#a = 9223372036854775807;
say "not reached";
