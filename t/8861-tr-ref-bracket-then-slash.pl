# kind: refused
# perl runs it: the second part has a delimiter of its own.
use v5.42;
my $s = "ab";
$s =~ tr{a}/b/;
