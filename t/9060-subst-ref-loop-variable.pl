# kind: refused
# perl changes the list's own element (D360).
use v5.42;
my @a = ("abc");
for my $v (@a) {
    $v =~ s/a/b/;
}
