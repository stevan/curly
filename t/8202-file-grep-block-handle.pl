# A handle opened in a grep block, after a call in the block, and read: the
# last run's `my $h` is let go as it ends (R1 of the 2026-11-29 review, D322).
use v5.42;
sub w($s) {
    open(my $o, '>', 'x.txt') or die "e\n";
    print $o $s, "\n";
    close($o);
    return 1;
}
my @in = qw(apple fig banana kiwi cherry);
my @kept = grep { w($_); open(my $h, '<', 'x.txt') or die "no\n"; my $l = <$h>; chomp($l); length($l) > 4 } @in;
say "@kept";
