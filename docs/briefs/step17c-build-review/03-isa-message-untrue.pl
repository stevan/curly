use v5.42;
use experimental 'class';
class Row :repr(ARRAY) { }
my $r = Row->new(1);
say $r isa UNIVERSAL ? "yes" : "no";
say $r isa main::Row ? "yes" : "no";
