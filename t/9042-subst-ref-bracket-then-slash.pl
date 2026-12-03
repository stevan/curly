# kind: refused
# perl takes /b/ for the replacement after a bracketed pattern.
use v5.42;
my $s = "ab";
$s =~ s{a}/b/;
