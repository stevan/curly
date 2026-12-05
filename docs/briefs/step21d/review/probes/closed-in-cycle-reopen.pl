use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    close($h->{fh});
    return 1;
}
w();
my $n = -s "f";
say "size $n";
open(my $g, ">", "f") or die "no\n";
print $g "AB";
close($g);
open(my $in, "<", "f") or die "no\n";
my $l = <$in>;
say "read [$l]";
