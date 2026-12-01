# kind: refused
# perl dies, Invalid CODE attribute: isa(Supplier) (T834; D340 cuts it).
use v5.42;
use experimental 'class';
my $s = sub :isa(Supplier) () { 1 };
