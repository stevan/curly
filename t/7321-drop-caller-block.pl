# kind: fault
# T700: a block of the caller's that ended, and the sub it calls next opens the file.
use v5.42;
sub reopen() {
    open(my $fh, ">>", "log.txt") or die "no\n";
    print $fh "sub\n";
    return;
}
for my $i (1 .. 2) {
    {
        open(my $g, ">>", "log.txt") or die "no\n";
        print $g "$i\n";
    }
    reopen();
}
