# kind: fault
# D48: undef where a string is wanted, on the left of =~; perl warns, and replaces nothing.
use v5.42;
say "before";
my $u;
$u =~ s/x/y/;
say "after";
