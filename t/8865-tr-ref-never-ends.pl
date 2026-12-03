# kind: refused
# perl does not compile it: Transliteration replacement not terminated.
use v5.42;
my $s = "ab";
$s =~ tr/a/b;
