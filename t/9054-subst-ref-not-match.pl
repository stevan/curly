# kind: refused
# perl makes the change and turns its count round (T935).
use v5.42;
my $s = "ab";
say $s !~ s/a/X/ ? "t" : "f";
