use v5.42;
use experimental 'class';
my $x = "file";
class C { field $p1 = $x; field $x = "field"; field $q1 = $x; method m { $x } method v { "$p1 $q1 " . $self->m } }
say C->new->v;
