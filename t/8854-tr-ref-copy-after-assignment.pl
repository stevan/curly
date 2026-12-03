# kind: refused
# perl runs it, in silence: the assignment is what it does (the census: son-audit/y/yl32.pl).
use v5.42;
my $s = "ab";
(my $w = $s) =~ tr/a/x/r;
