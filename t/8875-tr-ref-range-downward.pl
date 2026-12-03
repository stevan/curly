# kind: refused
# perl dies: Invalid range "z-a" in transliteration operator (T907).
use v5.42;
my $s = "ab";
$s =~ tr/z-a//d;
