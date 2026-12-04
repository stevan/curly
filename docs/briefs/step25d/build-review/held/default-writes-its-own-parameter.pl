use v5.42;
sub f(Maybe[Int] $m, $x = ($m = undef)) {
    return 0 unless defined $m;
    my Int $n = $m;
    return $n;
}
say f(3, 1); say f(3);
