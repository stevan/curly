use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub ig($x) { return 1; }
my $once = 0;
while (ig(mk("f")) && !$once) {
    $once = 1;
    my $n = -s "f";
    say "size $n";
    last;
}
