# kind: fault
# T906, D80: a substitution made in an element of an array a foreach is over; perl's loop variable would show it. None when nothing is replaced.
use v5.42;
my @a = ("ab", "cd");
for my $v (@a) {
    $a[1] =~ s/x/X/;
    say $v;
}
for my $v (@a) {
    $a[1] =~ s/c/C/;
    say $v;
}
