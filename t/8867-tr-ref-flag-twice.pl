# kind: refused
# perl takes it in silence, as one /d.
use v5.42;
my $s = "ab";
$s =~ tr/ab/c/dd;
