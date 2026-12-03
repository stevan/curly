# kind: refused
# perl is silent of a match alone (T938).
use v5.42;
my $s = "x";
$s =~ /x/;
