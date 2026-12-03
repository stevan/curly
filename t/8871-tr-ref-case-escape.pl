# kind: refused
# perl warns: Unrecognized escape \U passed through, and takes U (T920).
use v5.42;
my $s = "ab";
$s =~ tr/\Ua/X/;
