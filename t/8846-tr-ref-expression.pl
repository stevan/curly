# kind: refused
# perl does not compile it: Can't modify concatenation.
use v5.42;
my $s = "ab";
say $s . "c" =~ tr/a/b/;
