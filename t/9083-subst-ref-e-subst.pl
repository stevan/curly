# kind: refused
# perl sets $1 from the s/// for the rest of the replacement (T899).
use v5.42;
my $s = "ab";
$s =~ s/(a)/ "x" =~ s{(x)}{y}r . $1 /e;
