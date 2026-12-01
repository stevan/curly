# kind: refused
# the roles perl dies (17b-field-conflict): Field '$x' conflicts between "C" and "R".
use v5.42;
use experimental 'class';
role R { field $x; }
class C :does(R) { field $x; }
