use v5.42;
use experimental 'class';
class Row :repr(ARRAY) {
    method isa ($c) { return 0 }
    method size () { scalar @$self }
}
my $r = Row->new(1, 2);
say $r isa Row ? "yes" : "no";
say $r->size;
