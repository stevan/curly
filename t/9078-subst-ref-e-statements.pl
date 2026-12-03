# kind: refused
# perl keeps the last statement's value, in silence here.
use v5.42;
my $s = "ab";
$s =~ s/(a)/1; 2/e;
