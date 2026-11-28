# kind: refused
# perl prints ne,1 (T735).
use v5.42;
my $v = 'old';
sub ch() {
    $v = 'new';
    return 1;
}
sub two($p, $q) {
    return "$p$q";
}
say join ',', map { $_ } substr($v, 0, 2), ch();
