# kind: refused
# perl dies: Ambiguous range in transliteration operator (T920).
use v5.42;
my $s = "ab";
$s =~ tr/a-c-e/X/;
