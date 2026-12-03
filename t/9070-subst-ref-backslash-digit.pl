# kind: refused
# perl reads \2 as $2, and warns: \2 better written as $2 (T933).
use v5.42;
my $s = "ab";
$s =~ s/(a)(b)/[\2\1]/;
