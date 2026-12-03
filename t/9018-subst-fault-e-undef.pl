# kind: fault
# D353: an /e replacement whose value is undef; perl warns, and puts nothing there.
use v5.42;
my $s = "a b";
$s =~ s/(\w)/$1 eq "a" ? undef : $1/ge;
say $s;
