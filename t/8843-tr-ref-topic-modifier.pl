# kind: refused
# perl changes each element.
use v5.42;
my @a = ("ab");
tr/a/b/ for @a;
