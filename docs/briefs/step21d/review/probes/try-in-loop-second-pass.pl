use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
my $n;
for my $i (1 .. 2) {
    if ($i == 2) { $n = -s "f"; }
    try { die { fh => mk("f") } if $i == 1; } catch ($e) { my $k = 1; }
}
say "size $n";
