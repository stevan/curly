# kind: refused
# the roles perl dies (17b-role-later): Can't locate R.pm in @INC.
use v5.42;
use experimental 'class';
class C :does(R) { }
role R { }
