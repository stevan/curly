# kind: refused
# A changing tr stores a string in its place (T955).
use v5.42;
my Num $q = 0.5;
$q =~ tr/5/0/;
