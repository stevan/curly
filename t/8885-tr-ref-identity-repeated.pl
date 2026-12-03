# kind: refused
# perl never makes the place a string: b becomes b (T911).
use v5.42;
my $s = "ab";
$s =~ tr/bb/b/;
