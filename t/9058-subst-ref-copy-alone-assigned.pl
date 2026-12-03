# kind: refused
# perl warns of it after an assignment too, as it does not of a tr///r there (D362).
use v5.42;
my $s = "ab";
(my $w = $s) =~ s/a/b/r;
