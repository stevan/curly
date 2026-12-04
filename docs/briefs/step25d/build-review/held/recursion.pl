use v5.42;
sub f(Maybe[Int] $m, $d) {
    if (defined $m) { f(undef, 0) if $d; my Int $n = $m; say $n; }
    $m = undef;
    return 0;
}
f(3, 1);
