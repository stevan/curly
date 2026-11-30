# kind: refused
# perl prints ne1: through ? : and || too (T735).
use v5.42;
my $v = 'old';
sub ch() {
    $v = 'new';
    return 1;
}
sub two($p, $q) {
    return "$p$q";
}
say two((1 ? substr($v, 0, 2) : 'x'), ch());
