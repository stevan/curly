# kind: fault
# T700: the same, for writing.
use v5.42;
for my $i (1 .. 3) {
    open(my $fh, ">", "out.txt") or die "no\n";
    print $fh "$i\n";
    say $fh "s";
    printf $fh "%d\n", $i;
}
