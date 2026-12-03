# kind: refused
# perl maps by places in the complement: 'aYYb' for 'a1!b' (T903).
use v5.42;
my $s = "ab";
$s =~ tr/a-z/XY/c;
