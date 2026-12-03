use v5.42;
sub f($x //= 5,
      Int @rest) {
    return scalar(@rest);
}
sub g(Int $n //= 5,
      Int @rest) {
    return scalar(@rest);
}
my $s = "s";
my $which = $ARGV[0] // 0;
say f(1, 2);
if ($which == 1) { say f(undef, $s); }
if ($which == 2) { say g(undef, $s); }
if ($which == 3) { say f(1, $s); }
