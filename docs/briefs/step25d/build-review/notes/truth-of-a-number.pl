use v5.42;
sub f(Maybe[Int] $m) returns Int {
    if ($m) { return $m; }
    return 0;
}
say f(5), f(0), f(undef);
