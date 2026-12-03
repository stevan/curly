# kind: fault
# An element is Any.
use v5.42;
my @a = (1, [2]);
my Str $s = $a[0];
say $s;
my Str $t = $a[1];
say "after";
