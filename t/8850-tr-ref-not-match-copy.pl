# kind: refused
# perl does not compile it: Using !~ with tr///r doesn't make sense (T935).
use v5.42;
my $s = "ab";
say $s !~ tr/a/b/r;
