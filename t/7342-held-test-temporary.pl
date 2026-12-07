# kind: fault
# T999: what a test made is perl's while the body runs. No cycle. perl: size 0.
use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub ig($x) {
    return 1;
}
if (ig(mk("f"))) {
    my $n = -s "f";
    say "size $n";
}
