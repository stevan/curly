# kind: refused
# perl counts in $_, raises it, and matches $s against that as a pattern (T918).
use v5.42;
for ("aa") {
    my $s = "x4";
    say $s =~ tr/a// ** 2 ? "y" : "n";
}
