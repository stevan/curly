# kind: refused
# perl gives undef, and warns (T898).
use v5.42;
my $s = "ab";
$s =~ s/(a)/[$2]/;
