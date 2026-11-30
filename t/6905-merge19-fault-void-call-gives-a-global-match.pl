# kind: fault
# By hand (the merge of step 19 into main, T721): a sub called for nothing that gives back a match
# under /g. perl matches once there, as for one value, and the next match of the string begins
# where that one ended (pos): `my @l = $s =~ /a/g;` after it finds 2 of 3. D245's fault for what perl
# works out for one value in a call for nothing holds for it, before any of it is worked out.
use v5.42;
my $s = 'aaa';
sub f() { return $s =~ /a/g }
my @all = f();
say scalar(@all);
f();
my @l = $s =~ /a/g;
say scalar(@l);
