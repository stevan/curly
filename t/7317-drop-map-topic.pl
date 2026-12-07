# kind: fault
# T700: a map's $_.
use v5.42;
{
    open(my $o, ">", "f.txt") or die "no\n";
    my @n = map { print {$_} "map\n"; 1 } ($o);
    say scalar(@n);
}
open(my $r, "<", "f.txt") or die "no\n";
