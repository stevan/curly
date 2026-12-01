use v5.42; use experimental 'class';
role R { method v; method go { $self->v } }
class P { sub v($c) { "sub" } }
class C :isa(P) :does(R) { }
say C->new->go;
