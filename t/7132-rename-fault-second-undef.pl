# kind: fault
# D403, D48: both names are looked at before either is used: nothing is renamed.
use v5.42;
open(my $f, ">", "a") or die "no\n";
close($f);
my $u;
say rename("a", $u);
