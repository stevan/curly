# perl: '5'; the store goes through the reference (D328).
use v5.42;
my $x = 1;
my $r = \$x;
$$r = 5;
say $x;
