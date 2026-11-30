# By hand, with perl's answers (step 21b, T700): a handle that nothing the program can name holds is
# closed before an open of its file, though a slot of the frame that no statement will read again still had it.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
sub reopen() { open(my $fh, '>>', 'log.txt') or die "no\n"; print $fh "sub\n"; return; }
for my $i (1 .. 2) { { open(my $fh, '>>', 'log.txt') or die "no\n"; print $fh "$i\n"; } reopen(); }
show('log.txt');
my $again = \&reopen;
for my $i (3 .. 4) { { open(my $fh, '>>', 'log.txt') or die "no\n"; print $fh "$i\n"; } $again->(); }
show('log.txt');
