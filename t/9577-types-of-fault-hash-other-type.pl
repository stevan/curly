# kind: fault
# A hash's stamp is its values' type, exactly (D377).
use v5.42;
sub pass($x) { return $x; }
my Int %h = (a => 1);
say "before";
my HashRef[Str] $r = pass(\%h);
say "after";
