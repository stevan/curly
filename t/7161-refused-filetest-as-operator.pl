# kind: refused
# perl reads a file test, and dies: Can't use string ("5") as a symbol ref (T135).
use v5.42;
my $x = 5;
my $e = 2;
my $y = $x -e $e;
