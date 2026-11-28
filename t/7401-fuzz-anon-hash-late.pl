# kind: refused
# perl prints 5: `{ }` copies its values when the last is worked out (T780).
use v5.42;
my $x = 3;
my $r = {a => $x, b => ($x = 5)};
say $r->{a};
