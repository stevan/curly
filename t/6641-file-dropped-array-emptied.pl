# By hand, with perl's answers (step 21b, T700): a handle that nothing the program can name holds is
# closed before an open of its file, though a slot of the frame that no statement will read again still had it.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
my @fhs;
{ open(my $o, '>', 'f.txt') or die "no\n"; push @fhs, $o; }
print { $fhs[0] } "in array\n";
@fhs = ();
show('f.txt');
my @more;
{ open(my $o, '>', 'g.txt') or die "no\n"; push @more, $o; }
print { $more[0] } "popped\n";
pop @more;
show('g.txt');
