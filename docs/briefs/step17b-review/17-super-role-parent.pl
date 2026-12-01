use v5.42; use experimental 'class';
role R { method m { "R" } method n { "Rn" } }
class P { method m { "P" } method n { "Pn" } }
class C :isa(P) :does(R) { method m { "C" . $self->SUPER::m } method t { $self->SUPER::n } }
class D :isa(C) { method n { "D" . $self->SUPER::n } }
say C->new->m, " ", C->new->t, " ", D->new->n;
