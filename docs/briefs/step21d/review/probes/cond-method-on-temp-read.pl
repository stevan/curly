use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Writer {
    field $fh :param;
    method put($s) { print $fh $s; return 1; }
}
if (Writer->new(fh => mk("f"))->put(" there")) {
    open(my $in, "<", "f") or die "no\n";
    my $l = <$in>;
    say defined($l) ? "read [$l]" : "read nothing";
}
