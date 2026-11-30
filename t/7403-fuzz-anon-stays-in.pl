# kind: same
# What T780's refusal leaves in: a value worked out early, a change to
# another variable, a change before the variable is named, a later read.
use v5.42;
my $x = 3;
my $y = 1;
my $r = [$x + 0, ($x = 5)];
say "@{$r}";
my $s = [$x, ($y = 9), $y];
say "@{$s}";
my $t = [($x = 6), $x];
say "@{$t}";
my $h = {a => $x * 2, b => ($x = 1)};
say join(",", map { "$_=$h->{$_}" } sort keys %{$h});
