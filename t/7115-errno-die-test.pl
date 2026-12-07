# kind: warns
# D405, D272: an uncaught die exits with perl's errno, which a file test that could not ask left: 2.
use v5.42;
say "before";
say "gone" unless -e "nope";
die "stopped\n";
