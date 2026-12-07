# D413: and one another file was renamed over.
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
open(my $o, ">", "g") or die "no\n";
print $o "from g\n";
close($o);
say rename("g", "f");
say -s "f";
open(my $r, "<", "f") or die "no\n";
print <$r>;
close($r);
