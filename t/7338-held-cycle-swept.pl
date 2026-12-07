# kind: fault
# T997: a dead cycle an earlier collection swept still holds its leaf, to perl. perl: size 0.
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
