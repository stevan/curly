# A handle opened in a sort block, after a call in the block: the last
# comparison's `my $h` is let go as it ends (R1 of the 2026-11-29 review, D322).
use v5.42;
sub w($s) {
    open(my $o, '>', 'x.txt') or die "e\n";
    print $o $s, "\n";
    close($o);
    return 1;
}
my @list = map { "item" . $_ } 1 .. 3;
my @s = sort { w($a); open(my $h, '<', 'x.txt') or die "no\n"; my $l = <$h>; (length($l) <=> length($b)) || ($a cmp $b) } map { "s" x $_ } 1 .. 4;
say "@s";
