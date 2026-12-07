use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my @one = ({ fh => mk("f") });
my @two = @one;
@one = ();
$two[0] = undef;
my $n = -s "f";
say "size $n";
