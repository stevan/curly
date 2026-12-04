# kind: refused
# A read through ?: is a Maybe like any other (T958).
use v5.42;
my Int @a = (1);
my $c = 1;
my Int $x = $c ? $a[5] : 0;
