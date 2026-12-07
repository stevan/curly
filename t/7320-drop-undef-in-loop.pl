# kind: fault
# T700: a variable set to undef, in a loop.
use v5.42;
for my $i (1 .. 2) {
    my $o;
    open($o, ">>", "f.txt") or die "no\n";
    for my $h ($o) {
        print $h "$i\n";
    }
    $o = undef;
    open(my $r, "<", "f.txt") or die "no\n";
}
