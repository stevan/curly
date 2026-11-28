# kind: refused
# perl prints 7: the call changes $y before `[ ]` copies it (T780).
use v5.42;
my $y = 2;
sub f() { $y = 7; return 1 }
my $s = [$y, f()];
say $s->[0];
