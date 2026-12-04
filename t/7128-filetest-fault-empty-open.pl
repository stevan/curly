# kind: fault
# D402, T980: -z of a file open for appending; perl says 1.
use v5.42;
open(my $f, ">>", "a") or die "no\n";
print $f "hello";
say -z "a" ? "empty" : "not";
