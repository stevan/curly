# kind: refused
# perl works the element out for the .= and changes it.
use v5.42;
my @a = ("ab");
($a[0] .= "x") =~ s/a/b/;
