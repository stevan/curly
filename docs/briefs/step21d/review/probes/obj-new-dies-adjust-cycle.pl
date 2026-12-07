use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Node {
    field $fh = mk("f");
    field $me;
    ADJUST { $me = $self; die "no\n"; }
}
try { my $o = Node->new(); } catch ($e) { my $k = 1; }
my $n = -s "f";
say "size $n";
