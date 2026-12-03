# kind: refused
# perl reads an element of @&, undef, and warns (T931).
use v5.42;
my $s = "ab";
$s =~ s/(a)/[$&[0]]/;
