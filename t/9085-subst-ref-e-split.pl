# kind: refused
# perl leaves $1 as it was; D353 keeps a split out of the replacement.
use v5.42;
my $s = "ab";
$s =~ s/(a)/ join("", split(m{,}, "p,q")) /e;
