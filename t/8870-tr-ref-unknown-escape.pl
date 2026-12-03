# kind: refused
# perl warns: Unrecognized escape \d passed through, and takes d (T902).
use v5.42;
my $s = "ab";
$s =~ tr/\d/X/;
