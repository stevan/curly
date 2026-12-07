use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return 1;
}
w();

rename("f", "g") or die "no\n";
say -e "f" ? "f yes" : "f no";
say -e "g" ? "g yes" : "g no";
