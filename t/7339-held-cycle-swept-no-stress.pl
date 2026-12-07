# kind: fault
# env: CURLY_GC_STRESS=0
# T997: and with a collection only when one is needed, which is where the exact mend said 5.
use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub tie_to($leaf) {
    my $c = { leaf => $leaf };
    $c->{self} = $c;
    return 1;
}
my $leaf = { fh => mk("f") };
tie_to($leaf);
for my $i (1 .. 4) {
    my $big = "x" x 1000000;
}
$leaf = undef;
my $n = -s "f";
say "size $n";
