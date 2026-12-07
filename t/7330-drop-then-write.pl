# kind: fault
# D413 Q3, T995: opened to write again. perl may yet write what it held back over what the second handle wrote.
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
open(my $g, ">", "f") or die "no\n";
print $g "AB";
close($g);
