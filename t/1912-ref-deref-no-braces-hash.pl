# perl: '1,a' (D330).
use v5.42;
my $h = {a => 1};
say join ",", sort %$h;
