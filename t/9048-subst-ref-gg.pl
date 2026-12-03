# kind: refused
# perl takes /gg for /g.
use v5.42;
my $s = "ab";
$s =~ s/a/b/gg;
