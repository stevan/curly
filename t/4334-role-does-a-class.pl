# kind: refused
# the roles perl dies (17b-does-class): :does attribute requires a role but "P" is not one.
use v5.42;
use experimental 'class';
class P { }
class C :does(P) { }
