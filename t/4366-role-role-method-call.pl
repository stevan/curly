# kind: refused
# the roles perl dies (17b-role-call): Cannot invoke method "m" on a non-instance.
use v5.42;
use experimental 'class';
role R { method m { 1 } }
R->m;
