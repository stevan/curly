# D413: a file unlinked is no more, and a new file of its name is a new file, whatever number the system gives it.
use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $fh = mk("f");
    return 1;
}
w();
say unlink("f");
open(my $o, ">", "f") or die "no\n";
print $o "new\n";
close($o);
say -s "f";
open(my $r, "<", "f") or die "no\n";
print <$r>;
close($r);
