# kind: refused
# s/// stores a string in its place (T955).
use v5.42;
my Int @a = (1);
$a[0] =~ s/1/2/;
