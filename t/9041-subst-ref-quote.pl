# kind: refused
# perl takes ' for the delimiter, and interpolates nothing (T901).
use v5.42;
my $s = "ab";
$s =~ s'a'b';
