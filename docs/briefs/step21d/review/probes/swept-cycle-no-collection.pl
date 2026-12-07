use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub tie_to($leaf) {
    my $c = { leaf => $leaf };
    $c->{self} = $c;
    return 1;
}
my $leaf = { fh => mk("f") };
tie_to($leaf);
$leaf = undef;
my $n = -s "f";
say "size $n";
