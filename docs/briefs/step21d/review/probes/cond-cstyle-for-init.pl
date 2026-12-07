use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub ig($x) { return 1; }
sub size() { my $n = -s "f"; return $n; }
for (my $i = ig(mk("f")); $i < 2; $i++) { say "size " . size(); }
