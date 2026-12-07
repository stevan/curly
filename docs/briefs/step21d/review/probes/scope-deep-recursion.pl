use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub r($d, $fh) {
    if ($d == 0) { return 1; }
    return r($d - 1, $fh);
}
r(20, mk("f"));
my $n = -s "f";
say "size $n";
