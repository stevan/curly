# kind: refused
# the roles perl does not compile it (T815): Global symbol "$nope".
use v5.42;
use experimental 'class';
role R { method m { $nope } }
say "hi";
