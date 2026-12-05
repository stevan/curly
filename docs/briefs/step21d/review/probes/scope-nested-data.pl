use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my $d = { list => [1, { deep => [mk("f")] }] };
$d->{list}[1]{deep} = [];
my $n = -s "f";
say "size $n";
