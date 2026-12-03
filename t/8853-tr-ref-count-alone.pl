# kind: refused
# perl runs it, in silence.
use v5.42;
my $s = "ab";
$s =~ tr/a//;
