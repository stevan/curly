# kind: refused
# perl runs it; nothing is interpolated in either case.
use v5.42;
my $s = "ab";
$s =~ tr'a'b';
