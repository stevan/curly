# kind: refused
# perl leaves in $t what it last held when the test fails.
use v5.42;
my $s = "ab";
(my $t = $s) =~ tr/a/b/ if $s;
