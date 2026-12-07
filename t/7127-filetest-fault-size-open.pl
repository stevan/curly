# kind: fault
# D402, T980: -s of a file open for writing; perl says 0, what it has written being in its buffer.
use v5.42;
open(my $f, ">", "a") or die "no\n";
print $f "hello";
say "written";
say -s "a";
