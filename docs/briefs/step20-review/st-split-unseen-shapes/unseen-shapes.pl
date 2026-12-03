use v5.42;
# perl gives the unseen limit only when the right side of the list
# assignment is the split itself (in brackets or not), to targets that are
# not slices.
sub d($x) { defined $x ? "[$x]" : "u" }
{ my ($x, $y, $z) = (split(/,/, "a,,,"), "z"); say d($y); }   # perl: [z]
{ my ($x, $y) = (split /,/, "a,,,")[0, 1];     say d($y); }   # perl: u
{ my %h; @h{"a", "b"} = split /,/, "a,,,";     say d($h{b}); } # perl: u
{ my @a; @a[0, 1] = split /,/, "a,,,";         say d($a[1]); } # perl: u
{ my ($x, $y) = ((split /,/, "a,,,"));         say d($y); }   # perl: []
