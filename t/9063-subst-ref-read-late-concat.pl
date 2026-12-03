# kind: refused
# perl reads $x after the change: b1.
use v5.42;
my $x = "a";
my $y = $x . ($x =~ s/a/b/);
