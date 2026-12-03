# kind: refused
# perl 5.42 writes U+0100 over the next character when it holds the string as bytes (T910).
use v5.42;
my $s = "ab";
$s =~ tr/\x{2022}\x{e9}/\x{100}/;
