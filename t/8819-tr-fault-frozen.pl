# kind: fault
# D80, T906: a tr that changes an element of the array a foreach is over; perl's loop variable would show it.
use v5.42;
my @a = ("x", "y");
for my $v (@a) {
    $a[0] =~ tr/x/z/;
    say $v;
}
