# kind: fault
# T898: a group that took no part is undef in the replacement, which a string faults on; perl warns, and puts nothing there.
use v5.42;
my $s = "ab";
say "before";
$s =~ s/(a)(x)?b/[$1][$2]/;
say $s;
