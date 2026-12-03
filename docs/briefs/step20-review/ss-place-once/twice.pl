use v5.42;
# An index with a call in it: perl calls it once.
my @a = ("x", "x", "x");
my $n = 0;
sub at() { $n++; return 1 }
$a[at()] =~ s/x/y/;
say "@a $n";                         # x y x 1
