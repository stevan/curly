# kind: refused
# perl makes the string -e.
use v5.42;
my %h = (-e => 1);
