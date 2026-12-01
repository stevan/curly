# kind: refused
# the roles perl dies (17b-isa): Roles cannot use :isa.
use v5.42;
use experimental 'class';
class P { }
role R :isa(P) { }
