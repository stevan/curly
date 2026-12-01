# kind: refused
# the roles perl dies (17b-conflict): Method 'm' conflicts between "R1" and "R2".
use v5.42;
use experimental 'class';
role R1 { method m { 1 } }
role R2 { method m { 2 } }
class C :does(R1, R2) { }
