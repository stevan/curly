# kind: refused
# perl takes | for alternation of nothing with nothing: every character a field.
use v5.42;
my $s = "a,b";
my @f = split "|", $s;
