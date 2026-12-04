# The same `[1, 2]`, the same parameter: made with the type after `"a" . "b"`, and not after `uc("ab")`.
use v5.42;
sub total($label, ArrayRef[Int] $xs) {
    my $t = 0;
    $t += $_ for @$xs;
    return "$label: $t";
}
say total("a" . "b", [1, 2]);
say total(uc("ab"), [1, 2]);
