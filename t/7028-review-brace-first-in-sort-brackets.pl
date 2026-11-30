# kind: refused
# perl does not compile it: syntax error near "sort(({ " (T736).
use v5.42;
my $x = 'k';
my @s = sort(({ $x => 1 }->{k}), 'b');
say "@s";
