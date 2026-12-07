use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub ig($x) { return 1; }
sub size() { my $n = -s "f"; return $n; }
my $one = 1;
if ($one) { if (ig(mk("f"))) { say "size " . size(); } }
