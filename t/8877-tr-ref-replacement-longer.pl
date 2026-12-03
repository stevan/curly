# kind: refused
# perl warns: Replacement list is longer than search list (T907).
use v5.42;
my $s = "ab";
$s =~ tr/a/xyz/;
