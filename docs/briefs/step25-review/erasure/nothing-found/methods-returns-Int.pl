use v5.42;
use experimental "class";
class C { method returns { 3 } method Int { 4 } } say C->new->returns; say C->new->Int;
