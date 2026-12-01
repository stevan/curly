use v5.42;
use experimental 'class';
class Row :repr(ARRAY) {
    method items () { return @$self }
    method bare () { @$self }
    method pairs () { %$self }
}
class Bag :repr(HASH) {
    method all () { return %$self }
}
my $r = Row->new(5, 6, 7);
my $n = $r->items;
say $n;
my $m = $r->bare;
say $m;
my $b1 = Bag->new(a => 1);
my $h = $b1->all;
say $h;
say "n=" . $r->items;
