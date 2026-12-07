# kind: warns
# env: TZ=EST5EDT,M3.2.0,M11.1.0
# D408, T988: the C library looks for a file of the zone the first time, and what that leaves in errno an uncaught die exits with: 2.
use v5.42;
my @p = localtime(0);
say scalar(@p);
die "stopped\n";
