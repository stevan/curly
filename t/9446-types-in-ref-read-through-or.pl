# kind: refused
# A read through || is a Maybe like any other (T958).
use v5.42;
my Int @a = (1);
my Int $y = $a[5] || $a[6];
