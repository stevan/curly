# kind: fault
# D401, D275: a character past ASCII in a name; perl's bytes for it are by the string's past.
use v5.42;
use utf8;
my $n = "caf\x{e9}";
say -f $n ? "y" : "n";
