# kind: refused
# perl finds the end by counting brackets, and dies: Can't find string terminator (T936).
use v5.42;
my $s = "x";
$s =~ s{x}{ "a }e;
say "b";
