# D330: map EXPR, LIST and grep EXPR, LIST.
use v5.42;
say join ",", map lc, qw(A B);
say join ",", grep defined, (1, undef, 2);
say join ",", map length, qw(a bb);
say join ",", map "<$_>", qw(a b);
say join ",", map +($_ * 2), 1, 2;
say join ",", map { $_ * 2 } grep $_ % 2, 1 .. 5;
my %seen = map { ($_ => 1) } qw(a b);
say join ",", sort keys %seen;
