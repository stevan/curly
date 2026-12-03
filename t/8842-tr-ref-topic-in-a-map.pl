# kind: refused
# perl changes the list's elements, and gives the counts.
use v5.42;
my @a = ("ab");
my @n = map { tr/a/b/ } @a;
