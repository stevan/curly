use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
open(my $src, ">", "src") or die "no\n";
close($src);
my $made = 0;
for my $i (1 .. 60) {
    my $h = { n => $i };
    if (open(my $fh, "<", "src")) { $h->{fh} = $fh; $made++; }
    if ($i % 3 == 0) { $h->{self} = $h; }
    if ($i % 3 == 1) { my $c; $c = sub () { my $k = $c; return $h; }; }
    if ($i % 5 == 0) { my $pad = "x" x 300000; }
}
sub w() {
    my $h = { fh => mk("f") };
    my $o = { h => $h, list => [$h, $h, $h] };
    $h->{o} = $o;
    return 1;
}
w();
say "made $made";
my $n = -s "f";
say "size $n";
