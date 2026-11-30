# kind: refused
# perl prints new: the argument is read at its field's turn, after the default above it (T735, T427).
use v5.42;
use experimental 'class';
my $v = 'old';
sub ch() {
    $v = 'new';
    return 1;
}
class A {
    field $w = main::ch();
    field $got :param :reader;
}
say A->new(got => substr($v, 0))->got;
