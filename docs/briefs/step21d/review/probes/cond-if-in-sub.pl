use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub ig($x) { return 1; }
sub size() { my $n = -s "f"; return $n; }
sub w() {
    if (ig(mk("f"))) { return size(); }
    return 9;
}
my $r = w();
say "size $r";
