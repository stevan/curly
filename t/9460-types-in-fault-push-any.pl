# kind: fault
# A value of no known type is tested as it is stored (D374).
use v5.42;
my Int @a;
my $s = "x";
push @a, 1;
say "@a";
push @a, $s;
say "after";
