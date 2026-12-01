use v5.42;
use experimental 'class';
class Row :repr(ARRAY) {
    method items () { return @$self }
    method all () { join ",", map { $_ // "u" } @$self }
    method again () { return __CLASS__->new($self->items, reverse @$self) }
}
class Box :repr(SCALAR) { method get () { $$self } }
sub two () { return (1, 2) }
my %h = (a => 1, b => 2);
my $r = Row->new(two());
say $r->all;
say Row->new($r->items)->all;
say Row->new(map { $_ * 10 } $r->items)->all;
say Row->new(sort { $b <=> $a } $r->items)->all;
say Row->new(1 .. 3)->all;
say Row->new((7) x 3)->all;
say Row->new(@$r[1, 0])->all;
say Row->new(@h{qw(b a)})->all;
say Row->new(sort keys %h)->all;
say $r->again->all;
say Box->new(scalar(@$r))->get;
say Box->new(join "-", two())->get;
say Row->new(grep { $_ > 1 } two())->all;
say Row->new(@$r, @$r)->all;
