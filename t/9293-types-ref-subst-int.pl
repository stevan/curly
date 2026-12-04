# kind: refused
# s/// stores a string in its place (T955).
use v5.42;
my Int $n = 512;
$n =~ s/5/7/;
