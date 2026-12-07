# kind: fault
# T993: a closure in a variable it mentions. perl: size 0.
use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $fh = mk("f");
    my $c;
    $c = sub () { my $g = $c; return $fh; };
    return 1;
}
w();
my $n = -s "f";
say "size $n";
