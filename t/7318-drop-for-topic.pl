# kind: fault
# T700: a for's $_.
use v5.42;
{
    open(my $o, ">", "f.txt") or die "no\n";
    for ($o) {
        print {$_} "for it\n";
    }
}
open(my $r, "<", "f.txt") or die "no\n";
