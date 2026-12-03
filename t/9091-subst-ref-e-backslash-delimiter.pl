# kind: refused
# perl takes the backslash away before it reads the code: a/b (T930).
use v5.42;
my $s = "x";
$s =~ s/x/'\/'/e;
