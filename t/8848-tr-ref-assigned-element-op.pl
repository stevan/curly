# kind: refused
# perl appends, then changes the element.
use v5.42;
my @a = ("a");
($a[0] .= "b") =~ tr/a/z/;
