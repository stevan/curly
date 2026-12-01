# kind: refused
# the roles perl dies at the role (T821): Field '$x' conflicts between "L" and "B".
use v5.42;
use experimental 'class';
role B { field $x = 1; }
role L :does(B) { field $x = 2; }
