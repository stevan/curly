# kind: fault
# By hand (step 21b, T700; D276): the handle is held where the program can still reach it, so the open is the fault,
# where perl opens the file again and reads what its buffer has not yet written.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
sub opener() { open(my $fh, '>', 'f.txt') or die "no\n"; return $fh; }
my $kept = opener();
print $kept "kept\n";
open(my $r, '<', 'f.txt') or die "no\n";
say "not reached";
