# perl: '1' (D330).
use v5.42;
my $x = 1;
my $r = \$x;
say $$r;
