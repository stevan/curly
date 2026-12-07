# kind: fault
# T700: a sub that opens a log, prints and returns, called again. The idiom this step costs: perl runs it right.
use v5.42;
sub logit($i) {
    open(my $fh, ">>", "log.txt") or die "no\n";
    print $fh "$i\n";
    return;
}
for my $i (1 .. 3) {
    logit($i);
}
