# kind: fault
# perl dies: Can't use string ("1") as a HASH ref (D330, D112).
use v5.42;
my $r = 1;
say join ",", sort keys %$r;
