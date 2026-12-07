# kind: fault
# T700: the same, the sub called through a reference.
use v5.42;
sub reopen() {
    open(my $fh, ">>", "log.txt") or die "no\n";
    print $fh "sub\n";
    return;
}
my $again = \&reopen;
for my $i (3 .. 4) {
    {
        open(my $g, ">>", "log.txt") or die "no\n";
        print $g "$i\n";
    }
    $again->();
}
