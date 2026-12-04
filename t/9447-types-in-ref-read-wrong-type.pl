# kind: refused
# A read written at a typed place is still held to the type (D376).
use v5.42;
my Int @a = (1);
my Bool $b1 = $a[0];
