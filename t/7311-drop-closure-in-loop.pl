# kind: fault
# T700: a handle a closure held, the closure a my of the loop's block.
use v5.42;
for my $i (1 .. 3) {
    open(my $o, ">>", "f.txt") or die "no\n";
    my $w = sub ($s) { print $o $s; return; };
    $w->("closure $i\n");
}
