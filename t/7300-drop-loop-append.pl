# kind: fault
# T700: a my of a loop's block, dropped as each turn ends; the second turn's open. perl: 1 2 3 in the file.
use v5.42;
for my $i (1 .. 3) {
    open(my $fh, ">>", "log.txt") or die "no\n";
    print $fh "$i\n";
}
