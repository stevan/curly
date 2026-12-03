# kind: refused
# perl does not compile it: Numeric variables with more than one digit may not start with '0'.
use v5.42;
my $s = "ab";
$s =~ s/(a)/$01/;
