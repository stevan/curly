# kind: refused
# s/// after a bracketed assignment stores in the same place.
use v5.42;
my Int $n = 5;
($n = 512) =~ s/5/7/;
