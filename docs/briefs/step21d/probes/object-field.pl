use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Box {
    field $fh :param;
}
sub w() {
    my $o = Box->new(fh => mk("f"));
    return 1;
}
w();
my $n = -s "f";
say "size $n";
