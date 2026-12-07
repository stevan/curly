use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my $zero = 0;
if ($zero) { my $k = 1; } elsif ((my $fh = mk("f"))) { my $k = 2; }
my $n = -s "f";
say "size $n";
