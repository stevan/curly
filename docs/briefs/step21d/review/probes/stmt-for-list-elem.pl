use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
for my $x (1, { fh => mk("f") }, 3) {
    next if ref($x);
    next if $x == 1;
    my $n = -s "f";
    say "size $n";
}
