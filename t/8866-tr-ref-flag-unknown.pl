# kind: refused
# perl does not compile it: syntax error.
use v5.42;
my $s = "ab";
$s =~ tr/a/b/i;
