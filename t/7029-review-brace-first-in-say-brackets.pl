# kind: refused
# perl does not compile it: syntax error near "say(({ " (T736).
use v5.42;
my $x = 'k';
say(({ $x => 1 }->{k}));
