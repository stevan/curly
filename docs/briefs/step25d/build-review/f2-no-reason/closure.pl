use v5.42;
my Maybe[Int] $m = 3;
my $get = sub returns Int {
    return 0 unless defined $m;
    return $m;
};
say $get->();
