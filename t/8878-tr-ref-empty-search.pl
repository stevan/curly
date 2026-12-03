# kind: refused
# perl warns: Replacement list is longer than search list.
use v5.42;
my $s = "ab";
$s =~ tr//x/;
