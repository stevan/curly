# env: CURLY_GC_STRESS=0
# D402: with the knob off, a file closed and measured (a handle dropped: step 21d, D413, t/7328).
use v5.42;
sub w($n) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f "hello";
    close($f);
    return 1;
}
w("a");
say -s "a";
w("b");
say -z "b" ? "empty" : "written";
