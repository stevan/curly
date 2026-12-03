# kind: refused
# perl makes the change and gives the opposite of its count: '' and 'bb' (T935).
use v5.42;
my $s = "ab";
my $r = $s !~ tr/a/b/;
