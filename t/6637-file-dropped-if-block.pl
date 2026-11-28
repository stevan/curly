# By hand, with perl's answers (step 21b, T700): a handle that nothing the program can name holds is
# closed before an open of its file, though a slot of the frame that no statement will read again still had it.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
my $n = 2;
if ($n > 1) { open(my $o, '>', 'f.txt') or die "no\n"; print $o "in if\n"; }
open(my $r, '<', 'f.txt') or die "no\n"; print <$r>;
if ($n <= 5) { open(my $o, '>', 'g.txt') or die "no\n"; print $o "in unless\n"; } else { say "x"; }
show('g.txt');
{ open(my $o, '>', 'h.txt') or die "no\n"; print $o "in block\n"; }
show('h.txt');
