use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my $h = { fh => mk("f") };
sub f($x) {
    $h = undef;
    $x = undef;
    my $n = -s "f";
    say "size $n";
    return 1;
}
f($h);
