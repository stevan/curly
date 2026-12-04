# kind: refused
# A plain value stored where it cannot go (D379).
use v5.42;
my Int @a;
$a[0] = "x";
