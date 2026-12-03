# kind: refused
# perl stores the new string over the change: qaa (T900).
use v5.42;
my $s = "aaa";
$s =~ s/a/($s = "q")/e;
