# kind: fault
# D401, D48: undef for a name; perl warns and gives undef.
use v5.42;
say "before";
my $u;
say -e $u ? "y" : "n";
