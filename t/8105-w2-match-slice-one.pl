# kind: refused
# perl prints 5: a match under /g as the one index is a list, (2, 0), and the
# slice gives its last element (T783, D322).
use v5.42;
my $v = (5,6,7)["2 0" =~ /(\d)/g];
say $v;
