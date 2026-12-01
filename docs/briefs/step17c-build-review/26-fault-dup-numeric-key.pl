use v5.42;
use experimental 'class';
class Bag :repr(HASH) { method keys () { join ",", sort keys %$self } }
my $g = Bag->new(1, 'a', 1.0, 'b');
say $g->keys;
