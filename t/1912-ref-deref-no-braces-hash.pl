# perl: '1,a' (D328).
use v5.42;
my $h = {a => 1};
say join ",", sort %$h;
