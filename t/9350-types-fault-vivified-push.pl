# kind: fault
# push through an undef variable makes an array in it (T956).
use v5.42;
my Maybe[HashRef] $m;
say "before";
push @$m, 1;
say "after";
