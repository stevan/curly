# kind: fault
# T697: a handle a call gave to a print's block, and nothing else.
use v5.42;
sub maker() {
    open(my $t, ">>", "f.txt") or die "no\n";
    return $t;
}
print { maker() } "one\n";
open(my $r, "<", "f.txt") or die "no\n";
