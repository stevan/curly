# By hand, with perl's answers (step 21b, T700): a handle that nothing the program can name holds is
# closed before an open of its file, though a slot of the frame that no statement will read again still had it.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
for my $i (1 .. 3) {
    open(my $o, '>>', 'f.txt') or die "no\n";
    my $w = sub ($s) { print $o $s; return; };
    $w->("closure $i\n");
}
show('f.txt');
{ open(my $o, '>', 'g.txt') or die "no\n"; my $w = sub { print $o "dropped\n"; return; }; $w->(); $w = undef; }
show('g.txt');
