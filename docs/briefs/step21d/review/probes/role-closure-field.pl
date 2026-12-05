use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
role Tied {
    field $cb;
    field $k = 2;
    method go() { $cb = sub () { return $k; }; return 1; }
}
class Node :does(Tied) {
    field $fh :param;
}
sub w() {
    my $o = Node->new(fh => mk("f"));
    $o->go();
    return 1;
}
w();
my $n = -s "f";
say "size $n";
