use v5.42; use B;
# what floor/ceil give, IV or NV, and operations that tell the two apart
sub kind ($v) { my $b = B::svref_2object(\$v); my $f = $b->FLAGS; ($f & B::SVf_IOK ? "I" : "") . ($f & B::SVf_NOK ? "N" : "") . ($f & B::SVf_POK ? "P" : "") }
for my $x (1.5, -1.5, 2, -0.5, 0.5, 0, -0.0, 1e15, 1e16, 9007199254740991, 9007199254740992, 9007199254740993, 9223372036854775807, -9223372036854775808, 18446744073709551615, 1e19, 1e300, "1.5", "12", "0x10", " 12 ", "1e3", "inf", "-inf", "nan", 4503599627370496.5, 9007199254740990.5, -9007199254740991.5, 2**53, 2**53 - 0.5, 2**63, -2**63, 9223372036854775296) {
    no warnings;
    my ($f, $c) = (floor($x), ceil($x));
    say sprintf("%-22s floor %-22s %-3s ceil %-22s %-3s", $x, $f, kind($f), $c, kind($c));
}
