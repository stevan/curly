# kind: fault
# T990: and read. perl: nothing.
use v5.42;
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return 1;
}
w();
open(my $in, "<", "f") or die "no\n";
my $l = <$in>;
say defined($l) ? "read [$l]" : "read nothing";
