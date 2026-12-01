# kind: refused
# the roles perl dies (17b-role-new): Can't locate object method "new" via package "R".
use v5.42;
use experimental 'class';
role R { }
R->new;
