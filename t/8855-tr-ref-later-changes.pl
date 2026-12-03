# kind: refused
# perl prints 'b1': it reads $x after the change (T905).
use v5.42;
my $x = "a";
say $x, ($x =~ tr/a/b/);
