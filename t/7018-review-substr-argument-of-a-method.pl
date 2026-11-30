# kind: refused
# perl prints nenew (T735).
use v5.42;
use experimental 'class';
my $v = 'old';
class A {
    method two($p, $q) { return "$p$q" }
}
say A->new->two(substr($v, 0, 2), ($v = 'new'));
