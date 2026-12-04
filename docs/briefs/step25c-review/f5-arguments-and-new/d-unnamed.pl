use v5.42;
use experimental "class";
class A { method m(Int $x) { return "A" } method k(Int $x, Int $y = 2) { return "A" } method j(Int $x) { return "A" } method i(Int $x) { return "A" } }
class B :isa(A) { method m($) { return "B" } method k(Int $x, @rest) { return "B" . scalar @rest } method j { return "B" } method i(Int $x, Str $more = "x") { return "B" } }
my A $o = B->new;
say $o->m(1), $o->k(1, 2), $o->j(1), $o->i(1);
