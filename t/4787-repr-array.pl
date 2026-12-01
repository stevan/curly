# An ARRAY representation (step 17c; D339, D340, T829): `new` copies its
# list; the instance is the array, read and changed as any array through
# a reference; a copy of it is a plain array; methods named as builtins
# leave the builtins as they are (T831).
use v5.42;
use experimental 'class';

class Stack :repr(ARRAY) {
    method push (@v) { push @$self, @v; return scalar @$self }
    method pop () { return pop @$self }
    method shift () { return shift @$self }
    method join ($sep) { return join $sep, @$self }
    method sum () { my $t = 0; $t += $_ for @$self; return $t }
    method last_index () { return $#$self }
    method copy () { return [@$self] }
    method double () { $self->[$_] *= 2 for 0 .. $#$self; return $self }
}

class Queue :isa(Stack) {
    method take () { return $self->shift }
}

my @items = (3, 1, 2);
my $s = Stack->new(@items);
say $s->push(9), " ", $s->join(","), " | @items";
$s->[0] = 30;
say $s->[0], " ", $items[0], " ", scalar(@$s), " ", $s->last_index;
say $s->pop, " ", $s->sum;
my $copy = $s->copy;
push @$copy, 100;
say ref $copy, " ", scalar @$copy, " ", scalar @$s;
say $s->double->join("-");
say join ",", map { $_ + 1 } @$s;
say join ",", sort { $a <=> $b } @$s;

my $q = Queue->new(qw(a b c));
say $q->take, $q->take, " ", $q->join(""), " ", ref $q;
say $q isa Stack ? 1 : 0, $s isa Queue ? 1 : 0, $q isa Queue ? 1 : 0;
say reftype($q), " ", blessed($q);
my $empty = Stack->new;
say scalar(@$empty), " ", $empty->last_index, " ", defined $empty->pop ? "d" : "u";
my $t = $s;
say $t == $s ? "same" : "diff", " ", Stack->new(@$s) == $s ? "same" : "diff";
