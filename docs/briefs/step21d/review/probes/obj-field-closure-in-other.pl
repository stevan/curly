use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Node {
    field $fh :param;
    field $cb;
    field $k;
    method go() { $k = sub () { return $cb; }; $cb = sub () { return $k; }; return 1; }
}
sub w() {
    my $o = Node->new(fh => mk("f"));
    $o->go();
    return 1;
}
w();
my $n = -s "f";
say "size $n";
