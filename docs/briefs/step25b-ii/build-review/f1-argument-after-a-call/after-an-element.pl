# An element read through a reference before it, and the `[ ... ]` has no type.
use v5.42;
sub total($label, ArrayRef[Int] $xs) {
    my $t = 0;
    $t += $_ for @$xs;
    return "$label: $t";
}
my @names = ("n");
my $names = \@names;
say total($names[0], [1, 2]);
say total($names->[0], [1, 2]);
