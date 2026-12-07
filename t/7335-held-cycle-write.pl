# kind: fault
# T995: and written again. perl: the file is hello as it exits.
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
open(my $g, ">", "f") or die "no\n";
print $g "AB";
close($g);
die "stop\n";
