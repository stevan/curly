use v5.42;
sub f($m) {
    defined $m || die "no value\n";
    return $m + 1;
}
say f(4);
