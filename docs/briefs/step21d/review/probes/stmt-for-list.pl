use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub ig($x) { return 1; }
for my $i (ig(mk("f"))) {
    my $n = -s "f";
    say "size $n";
}
