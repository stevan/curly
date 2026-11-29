# kind: refused
# perl prints [5]: a readline as the one index is every line left, (1, 0), and
# the slice gives its last element (T784, D322).
# stdin: 1\n0\n
use v5.42;
my $v = (5,6)[<STDIN>];
say "[$v]";
