# kind: fault
# T1000: a die's value is perl's for the whole catch. No cycle. perl: size 0.
use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    try {
        die mk("f");
    } catch ($e) {
        $e = undef;
        my $n = -s "f";
        say "size $n";
    }
    return 1;
}
w();
