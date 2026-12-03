# kind: refused
# perl takes \cA for U+0001.
use v5.42;
my $s = "ab";
$s =~ tr/\cA/X/;
