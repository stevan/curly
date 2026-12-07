# A handle opened in a map block, after a call in the block: the last run's
# `my $h` is let go as the run ends, so the call's collection closes it and
# the next open of the file is allowed (R1 of the 2026-11-29 review, D322).
use v5.42;
sub w($s) {
    open(my $o, '>', 'x.txt') or die "e\n";
    print $o $s, "\n";
    close($o);
    return 1;
}
my @list = map { "item" . $_ } 1 .. 3;
my @out = map { w($_ . "!"); open(my $h, '<', 'x.txt') or die "no\n"; my $l = <$h>; chomp($l); "<" . $_ . ":" . $l . ">" } grep { length($_) > 0 } sort { $a cmp $b } @list;
say join(" ", @out);
