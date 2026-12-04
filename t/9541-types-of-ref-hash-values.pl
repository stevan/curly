# kind: refused
# A hash's reference is held to its values' type (D377).
use v5.42;
my Int %h;
my HashRef[Str] $r = \%h;
