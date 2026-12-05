use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Node {
    field $k :param = 1;
}
try { my $o = Node->new(zzz => mk("f")); } catch ($e) { my $k = 1; }
my $n = -s "f";
say "size $n";
