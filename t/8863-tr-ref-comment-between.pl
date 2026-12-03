# kind: refused
# perl takes the comment for a comment (T937).
use v5.42;
my $s = "ab";
$s =~ tr{a} # c
{b};
