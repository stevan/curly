# D330: split /.../ splits $_, and split alone is awk's way of $_, where a for, a map or a grep gives it.
use v5.42;
for ("a b  c") {
    my @w = split;
    say scalar(@w), " $w[2]";
}
for ("x,y") {
    my @f = split /,/;
    say "@f";
}
my @pairs = map { [split /=/] } split /,/, "x=1,y=22";
say $pairs[1][0], $pairs[1][1];
