# kind: fault
# D112: an /e replacement whose value is a reference; perl puts its address there.
use v5.42;
my $s = "x";
$s =~ s/x/[1]/e;
say $s;
