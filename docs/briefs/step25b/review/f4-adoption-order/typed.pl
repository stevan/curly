use v5.42;
# Adoption depends on the order of two calls that only read.
sub show(ArrayRef[Str] $xs) { say "@$xs"; return }
sub total(ArrayRef[Int] $xs) { my $t = 0; $t += $_ for @$xs; return $t }
my $d = [1, 2, 3];
say total($d); show($d);         # Int first: fine
my $e = [1, 2, 3];
show($e); say total($e);         # Str first: stamped Str, and total faults
my $none = [];
show($none); say total($none);   # an EMPTY array, stamped Str by show
