# kind: refused
# the roles perl dies at the call (T433): Can't locate object method "m" via package "R".
use v5.42;
use experimental 'class';
role R { method m { $self->SUPER::m() } }
