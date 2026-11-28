# By hand, with perl's answers (step 21b, T700): a handle that nothing the program can name holds is
# closed before an open of its file, though a slot of the frame that no statement will read again still had it.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
{ open(my $o, '>', 'f.txt') or die "no\n"; for my $h ($o) { print $h "foreach\n"; } }
show('f.txt');
{ open(my $o, '>', 'g.txt') or die "no\n"; my @n = map { print {$_} "map\n"; 1 } ($o); say scalar(@n); }
show('g.txt');
{ open(my $o, '>', 'k.txt') or die "no\n"; for ($o) { print {$_} "for it\n"; } }
show('k.txt');
