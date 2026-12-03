# kind: fault
# D36: an /e replacement whose value is a whole Num from 10^15; perl prints it 1e+15 here, and as an integer once it has been used as one.
use v5.42;
my $s = "x";
$s =~ s/x/1e15/e;
say $s;
