use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my %h;
my $x = { fh => mk("f") };
$h{$x} = 1;
$x = undef;
my $n = -s "f";
say "size $n";
