# kind: refused
# perl reads $x after the change: b1 (T905).
use v5.42;
my $x = "a";
say $x, ($x =~ s/a/b/);
