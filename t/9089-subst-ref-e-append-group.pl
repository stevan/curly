# kind: refused
# perl dies: Modification of a read-only value attempted (T934).
use v5.42;
my $s = "ab";
$s =~ s/(a)/$1 .= "x"/e;
