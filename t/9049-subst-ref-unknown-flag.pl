# kind: refused
# perl does not compile it: Unknown regexp modifier "/q".
use v5.42;
my $s = "ab";
$s =~ s/a/b/q;
