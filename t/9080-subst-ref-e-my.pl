# kind: refused
# perl takes the declaration, and its value.
use v5.42;
my $s = "ab";
$s =~ s/(a)/my $q = 1/e;
