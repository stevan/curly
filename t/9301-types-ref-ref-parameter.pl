# kind: refused
# A parameter is written through as a my is (T954).
use v5.42;
sub g(Int $n) {
    my $q = \$n;
    return $q;
}
