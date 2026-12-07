use v5.42;
no warnings 'recursion';
# A runaway recursion with a few lines of arithmetic: today the limit on
# recursion (D68) stops it with a fault; it must under 22e too.
sub walk($n, $acc) {
    my $p = ($n * 31 + 7) % 1000003;
    my $q = ($p * $p - $n) % 65521;
    my $c = $p + $q * 2 - $n % 13;
    $acc = $acc + 1 if $c > 100 && $c < 1000000;
    my $d = ($c * 17 + $p) % 9973;
    my $e = ($d * $d + $q - $c) % 32749;
    $acc = $acc - 1 if $e > 1000 && $e < 30000 && $d != 5;
    return walk($n + 1, ($acc + $c) % 1000);
}
say walk(0, 0);
