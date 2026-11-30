# kind: refused
# perl prints ne1: substr among arguments is the piece of the string itself, read when the sub copies it (T735).
use v5.42;
my $v = 'old';
sub ch() {
    $v = 'new';
    return 1;
}
sub two($p, $q) {
    return "$p$q";
}
say two(substr($v, 0, 2), ch());
