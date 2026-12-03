# kind: fault
# T911: a tr that changes nothing still makes the place a string, which perl's loop variable shows: 0.999999999999999.
use v5.42;
my @a = (1/3);
for my $v (@a) {
    $a[0] =~ tr/z/y/;
    say $v * 3;
}
