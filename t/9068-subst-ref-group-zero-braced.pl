# kind: refused
# perl puts the program's name there (T932).
use v5.42;
my $s = "ab";
$s =~ s/(a)/[${0}]/;
