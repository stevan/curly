use v5.42; use experimental 'class';
role R { field $x = 1; method rx { $x } }
class C :does(R) { method m { my $x = 5; $x + $self->rx } }
say C->new->m;
