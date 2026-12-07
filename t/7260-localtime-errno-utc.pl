# kind: dies
# D408, T988: and with the zone the tests have, whatever the C library leaves.
use v5.42;
my $s = localtime(0);
say $s;
my @g = gmtime(0);
die "stopped\n";
