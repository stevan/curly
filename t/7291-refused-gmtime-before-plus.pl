# kind: refused
# perl takes + 1 for its argument: the second after the epoch.
use v5.42;
my $s = gmtime + 1;
