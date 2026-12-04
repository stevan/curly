use v5.42;
sub f(Maybe[Int] $m) returns Int {
    defined $m or return -1;
    !defined $m and die "never\n";
    return $m;
}
say f(4);
say f(undef);
