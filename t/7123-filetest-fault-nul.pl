# kind: fault
# D401, D275: a NUL in a name; perl warns, Invalid \0 character in pathname for ftis, and gives undef.
use v5.42;
my $n = "a\0b";
say -e $n ? "y" : "n";
