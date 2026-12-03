use v5.42;
use experimental 'class';
class Stack :repr(ARRAY) {
    method push (@items) { push @$self, @items; return }
    method peek () { return $self->[-1] }
}
my $st = Stack->new(1, 2);
my $r = $st;
$st->push(3);
say $st->peek, " ", ref($st), " ", scalar(@$r);
