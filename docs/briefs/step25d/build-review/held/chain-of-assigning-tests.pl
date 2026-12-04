use v5.42;
sub f(Maybe[Int] $k) {
    if (defined(my Maybe[Int] $v = $k)) { say "d"; }
    elsif (!defined($v = $k)) { say "u"; }
    else { my Int $n = $v; say $n; }
    return 0;
}
f(1); f(undef);
