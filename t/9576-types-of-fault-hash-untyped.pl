# kind: fault
# A hash with no stamp (D377).
use v5.42;
sub labels(HashRef[Str] $of) { return scalar(keys %$of); }
my %plain = (a => "b");
say labels({ map { ($_ => $plain{$_}) } sort keys %plain });
say labels(\%plain);
