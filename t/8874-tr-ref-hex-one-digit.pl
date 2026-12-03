# kind: refused
# perl takes \xg for U+0000 and g.
use v5.42;
my $s = "ab";
$s =~ tr/\xg/X/;
