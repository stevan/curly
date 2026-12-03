# kind: fault
# An empty body gives undef (T951).
use v5.42;
sub empty() returns Int { }
say "before";
my $x = empty();
say "after";
