# kind: refused
# perl takes the # for the second part's delimiter (T937).
use v5.42;
my $s = "ab";
$s =~ tr{a}#b#;
