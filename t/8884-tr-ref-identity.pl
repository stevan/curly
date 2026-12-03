# kind: refused
# perl never makes the place a string (T911).
use v5.42;
my $s = "ab";
$s =~ tr/0-9/0-9/;
