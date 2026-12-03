# kind: refused
# perl leaves $1 as it was; D353 keeps a tr out of the replacement.
use v5.42;
my $s = "ab";
$s =~ s/(b)/$s =~ tr{a-z}{A-Z}r/e;
