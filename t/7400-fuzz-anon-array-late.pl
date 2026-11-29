# kind: refused
# perl prints 5 5: `[ ]` copies its items when the last is worked out (T780).
use v5.42;
my $x = 3;
my $r = [($x //= 1), ($x = 5)];
say "@{$r}";
