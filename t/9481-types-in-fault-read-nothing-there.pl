# kind: fault
# A read written at a typed place faults when nothing is there (D376).
use v5.42;
my Int @a = (1);
my Int $x = $a[0];
say $x;
my Int $y = $a[5];
say "after";
