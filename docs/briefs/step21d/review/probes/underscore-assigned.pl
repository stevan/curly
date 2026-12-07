use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
$_ = mk("f");
$_ = undef;
my $n = -s "f";
say "size $n";
