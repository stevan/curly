use v5.42;
sub f(Maybe[Int] $m) returns Int {
    my Int $t = 0;
    return 0 unless defined $m;
    do { $t += $m; $m = $m < 3 ? $m + 1 : undef; } while (defined $m);
    return $t;
}
say f(1);
