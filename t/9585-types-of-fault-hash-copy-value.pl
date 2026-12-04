# kind: fault
# A hash copied at a typed place: each value is tested (D377).
use v5.42;
my %plain = (a => 1, b => [2]);
say "before";
my HashRef[Int] $h = { map { ($_ => $plain{$_}) } sort keys %plain };
say "after";
