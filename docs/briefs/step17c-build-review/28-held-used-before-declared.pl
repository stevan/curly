use v5.42;
use experimental 'class';
sub make () { return Sub->new(1, 2) }
my $early = make();
say ref $early, " ", scalar(@$early);
class Holder {
    field $s :param :reader;
    field @list;
    ADJUST { @list = ($s, $s) }
    method count () { scalar @list }
    method first () { $list[0] }
}
class Base :repr(ARRAY) {
    method size () { scalar @$self }
}
class Sub :isa(Base) { }
my $h = Holder->new(s => $early);
say $h->count, " ", ref $h->first, " ", $h->first == $early ? "same" : "diff";
say ref $h->s, " ", $h->s->size;
