# By hand, with perl's answers (step 21b, T700): a handle that nothing the program can name holds is
# closed before an open of its file, though a slot of the frame that no statement will read again still had it.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
try { open(my $o, '>', 'f.txt') or die "no\n"; print $o "in try\n"; die "thrown\n"; } catch ($e) { print "caught $e"; }
show('f.txt');
try { open(my $o, '>', 'g.txt') or die "no\n"; print $o "in try\n"; } catch ($e) { print "caught $e"; }
show('g.txt');
sub thrower($h) { print $h "from sub\n"; die "deep\n"; }
try { open(my $o, '>', 'k.txt') or die "no\n"; thrower($o); } catch ($e) { print "caught $e"; }
show('k.txt');
