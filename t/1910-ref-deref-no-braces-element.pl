# perl: '1'; $$r[0] is $r->[0] (D330, T246).
use v5.42;
my $r = [1, 2];
say $$r[0];
