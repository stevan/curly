# kind: fault
# D407, T985: the greatest Int; perl warns and gives undef.
use v5.42;
my $s = gmtime(9223372036854775807);
say defined($s) ? $s : "undef";
