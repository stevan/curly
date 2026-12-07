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
    return 1;
}
w();

opendir(my $d, ".") or die "no\n";
my @n = sort(grep { $_ ne "." && $_ ne ".." && $_ ne "t" } readdir($d));
say "@n";
