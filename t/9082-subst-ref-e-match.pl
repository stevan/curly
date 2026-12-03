# kind: refused
# perl sets $1 from the match for the rest of the replacement (T899).
use v5.42;
my $s = "ab";
$s =~ s/(a)/ "x" =~ m{(x)} ? $1 : 0 /e;
