# kind: fault
# By hand (step 21b, T700; D276): the handle is held where the program can still reach it, so the open is the fault,
# where perl opens the file again and reads what its buffer has not yet written.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
my @keep;
for my $i (1 .. 2) { open(my $fh, '>>', 'log.txt') or die "no\n"; print $fh "$i\n"; push @keep, $fh; }
say "not reached";
