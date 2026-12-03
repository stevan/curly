# kind: refused
# perl takes | for the delimiter.
use v5.42;
my $s = "ab";
$s =~ s|a|b|;
