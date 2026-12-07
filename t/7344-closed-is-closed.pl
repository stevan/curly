# D413: a handle closed with close is closed to perl too: its file is read, measured, appended to and written again.
use v5.42;
sub logit($i) {
    open(my $fh, ">>", "log.txt") or die "no\n";
    print $fh "$i\n";
    close($fh);
    return;
}
for my $i (1 .. 3) {
    logit($i);
}
say -s "log.txt";
say -z "log.txt" ? "empty" : "not empty";
open(my $r, "<", "log.txt") or die "no\n";
print <$r>;
close($r);
open(my $w, ">", "log.txt") or die "no\n";
print $w "again\n";
close($w);
say -s "log.txt";
