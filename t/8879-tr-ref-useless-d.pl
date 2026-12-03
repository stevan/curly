# kind: refused
# perl warns: Useless use of /d modifier in transliteration operator (T922).
use v5.42;
my $s = "ab";
$s =~ tr/a-c/A-C/d;
