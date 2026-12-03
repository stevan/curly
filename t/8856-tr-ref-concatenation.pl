# kind: refused
# perl prints 'b1' (T905).
use v5.42;
my $s = "a";
say $s . ($s =~ tr/a/b/);
