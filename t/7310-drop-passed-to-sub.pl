# kind: fault
# T700: a handle a sub was given, turn after turn.
use v5.42;
sub put($h, $s) {
    print $h $s;
    return;
}
for my $i (1 .. 3) {
    open(my $o, ">>", "f.txt") or die "no\n";
    put($o, "line $i\n");
}
