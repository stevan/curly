# kind: refused
# perl prints ne1: sprintf may assign to its arguments (%n), so they are places (T735).
use v5.42;
my $v = 'old';
sub ch() {
    $v = 'new';
    return 1;
}
sub two($p, $q) {
    return "$p$q";
}
say sprintf('%s%s', substr($v, 0, 2), ch());
