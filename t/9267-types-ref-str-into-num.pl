# kind: refused
# A string is no Num.
use v5.42;
my Str $s = "1.5";
my Num $x = $s;
