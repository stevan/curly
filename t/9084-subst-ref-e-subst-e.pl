# kind: refused
# perl reads the inner s///e as code of its own, and sets $1 from it (T899).
use v5.42;
my $s = "ab";
$s =~ s{(a)}{ "x" =~ s/x/1/er }e;
