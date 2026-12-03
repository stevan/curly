# kind: fault
# D80: a split into an element of the array a foreach is over, which perl's loop variable would show.
use v5.42;
my @a = ("a,b", "c");
for my $v (@a) {
    ($a[1]) = split /,/, $v;
}
