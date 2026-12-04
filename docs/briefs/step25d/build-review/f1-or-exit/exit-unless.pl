use v5.42;
sub f(Maybe[Int] $m) returns Int {
    exit 3 unless defined $m;
    return $m;
}
say f(4);
say f(undef);
