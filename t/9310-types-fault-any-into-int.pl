# kind: fault
# A variable with no annotation is Any: tested as it runs (D368).
use v5.42;
my $u = "x";
say "before";
my Int $n = $u;
say "after $n";
