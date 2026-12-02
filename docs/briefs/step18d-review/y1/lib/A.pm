use v5.42;
package A;
my $count = 0;
say "body";
sub tick :export () { $count = $count + 1; $count }
1;
