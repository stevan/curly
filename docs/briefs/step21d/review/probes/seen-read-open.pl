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

open(my $g, "<", "f") or die "no\n";
my $l = <$g>;
say defined($l) ? "read [$l]" : "read nothing";
