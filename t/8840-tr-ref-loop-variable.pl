# kind: refused
# perl changes the array's element: 'bb'.
use v5.42;
my @a = ("ab");
for my $x (@a) {
    $x =~ tr/a/b/;
}
