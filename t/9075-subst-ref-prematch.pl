# kind: refused
# perl puts the text before the match there.
use v5.42;
my $s = "ab";
$s =~ s/b/[$`]/;
