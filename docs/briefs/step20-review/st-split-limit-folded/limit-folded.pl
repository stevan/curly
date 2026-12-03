use v5.42;
# perl gives a split assigned to N scalars a limit of N + 1 when its limit
# is a constant that folds to the integer 0 (op.c, newASSIGNOP: OP_CONST,
# SvIOK, SvIVX == 0), however the constant is written; never when the limit
# is a variable, even one that is 0 as the program runs.
sub d($x) { defined $x ? "[$x]" : "u" }
{ my ($x, $y) = split /,/, "a,,,", 1 - 1;     say d($y); }   # perl: []
{ my ($x, $y) = split /,/, "a,,,", -0;        say d($y); }   # perl: []
{ my ($x, $y) = split /,/, "a,,,", 2 * 0;     say d($y); }   # perl: []
{ my ($x, $y) = split /,/, "a,,,", length(""); say d($y); }  # perl: []
{ my ($x, $y) = split /,/, "a,,,", 0x0;       say d($y); }   # perl: []
{ my $z = 0; my ($x, $y) = split /,/, "a,,,", $z; say d($y); }  # perl: u
{ my ($x, $y) = split /,/, "a,,,", 0;         say d($y); }   # perl: []
