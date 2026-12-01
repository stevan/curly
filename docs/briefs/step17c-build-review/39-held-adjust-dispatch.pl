use v5.42;
use experimental 'class';
class Base :repr(HASH) {
    ADJUST { $self->{log} = [ref($self) . ":" . $self->kind . ":" . __CLASS__] }
    method kind () { "base" }
    method log () { join ";", @{ $self->{log} } }
}
class Mid :isa(Base) {
    ADJUST { push @{ $self->{log} }, "mid sees " . $self->kind }
    method kind () { "mid" }
}
class Leaf :isa(Mid) {
    ADJUST { die "no x\n" unless exists $self->{x} }
    method kind () { "leaf" }
}
say Base->new->log;
say Mid->new->log;
say Leaf->new(x => 1)->log;
try { Leaf->new(y => 1); say "made" } catch ($e) { print "caught $e" }
my $ok = Leaf->new(x => 2);
say $ok isa Mid ? "mid" : "not";
