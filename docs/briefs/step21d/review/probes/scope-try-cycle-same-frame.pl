use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
try { my $h = { fh => mk("f") }; $h->{self} = $h; die "x\n"; } catch ($e) {
    my $n = -s "f";
    say "size $n";
}
