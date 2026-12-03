# kind: refused
# perl goes through $1 as a reference, and dies under strict refs.
use v5.42;
my $s = "ab";
$s =~ s/(a)/[$1->[0]]/;
