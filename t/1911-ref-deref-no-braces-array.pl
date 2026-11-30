# perl: '1 2' (D328).
use v5.42;
my $r = [1, 2];
my @c = @$r;
say "@c";
