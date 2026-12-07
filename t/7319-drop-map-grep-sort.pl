# kind: fault
# T700: what a map, a grep and a sort held, in the block that is still running: the variable set to undef.
use v5.42;
{
    open(my $o, ">", "f.txt") or die "no\n";
    my @n = map { print {$_} "map\n"; 1 } ($o);
    my @m = grep { print {$_} "grep\n"; 1 } ($o);
    my @s = sort { 0 } ($o, $o);
    @s = ();
    @m = ();
    $o = undef;
    open(my $r, "<", "f.txt") or die "no\n";
    say scalar(@n), scalar(@m);
}
