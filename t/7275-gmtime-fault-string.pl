# kind: fault
# D407, D40: a string that is no number; perl warns and takes 0.
use v5.42;
my $w = "today";
say scalar(gmtime($w));
