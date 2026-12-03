# kind: refused
# perl answers this one way; refused with the rest (T910).
use v5.42;
my $s = "ab";
$s =~ tr/a-c/\x{100}-\x{102}/;
