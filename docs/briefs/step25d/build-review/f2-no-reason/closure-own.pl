use v5.42;
my Maybe[Int] $m = 3;
my $get = sub returns Int {
    my Maybe[Int] $n = $m;
    return 0 unless defined $n;
    return $n;
};
say $get->();
