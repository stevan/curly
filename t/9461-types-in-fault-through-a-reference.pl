# kind: fault
# A store through a reference is held to the container's stamp (D374).
use v5.42;
my Int @a = (1, 2, 3);
my $r = \@a;
say "before";
push @$r, "four";
say "@a";
