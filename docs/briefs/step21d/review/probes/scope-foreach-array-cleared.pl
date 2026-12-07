use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my @l = ({ fh => mk("f") });
for my $h (@l) { my $k = 1; }
@l = ();
my $n = -s "f";
say "size $n";
