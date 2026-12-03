# kind: refused
# perl reads the body from the lines after the s///.
use v5.42;
my $s = "a";
$s =~ s/a/<<END/e;
x
END
