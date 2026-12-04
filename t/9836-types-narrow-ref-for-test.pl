# kind: refused
# No part of a for (;;) is a region (D394).
use v5.42;
my Maybe[Int] $m = 1;
for (my $i = 0; defined $m; $i++) { my Int $n = $m; $m = undef; }
