# kind: fault
# T700: a my of an if's block.
use v5.42;
my $n = 2;
if ($n > 1) {
    open(my $o, ">", "f.txt") or die "no\n";
    print $o "in if\n";
}
open(my $r, "<", "f.txt") or die "no\n";
