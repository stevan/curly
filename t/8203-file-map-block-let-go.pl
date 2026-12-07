# What a map block's `my` held is let go as each run ends (R1 of the
# 2026-11-29 review, D322), and a closure or a reference that took it still
# has it; a handle in a nested block of a map, and in a grep in a map.
use v5.42;
sub w($s) {
    open(my $o, '>', 'x.txt') or die "e\n";
    print $o $s, "\n";
    close($o);
    return 1;
}
my @subs = map { my $x = $_ * 10; my @a = ($x, $x + 1); sub { "$x/@a" } } 1 .. 3;
say join(" ", map { $_->() } @subs);
my @refs = map { my $y = "r$_"; \$y } 1 .. 3;
say join(" ", map { $_->$* } @refs);
my @got = map { w("n$_"); my $r = ""; if ($_ > 0) { open(my $h, '<', 'x.txt') or die "no\n"; $r = <$h>; chomp($r); } $r } 1 .. 3;
say "@got";
my @nested = map { my $o = $_; w("o$o"); join(",", grep { w("i$o$_"); open(my $h, '<', 'x.txt') or die "no\n"; my $l = <$h>; chomp($l); $l ne "" } 1 .. 2) } 1 .. 2;
say "@nested";
