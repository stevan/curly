# By hand, with perl's answers (step 21b, T700): a handle that nothing the program can name holds is
# closed before an open of its file, though a slot of the frame that no statement will read again still had it.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
{
    open(my $o, '>', 'g.txt') or die "no\n";
    my @n = map { print {$_} "map\n"; 1 } ($o);
    my @m = grep { print {$_} "grep\n"; 1 } ($o);
    my @s = sort { 0 } ($o, $o);
    @s = ();
    @m = ();
    $o = undef;
    show('g.txt');
    say scalar(@n), scalar(@m);
}
for my $i (1 .. 2) {
    my $o;
    open($o, '>>', 'h.txt') or die "no\n";
    for my $h ($o) { print $h "$i\n"; }
    $o = undef;
    show('h.txt');
}
