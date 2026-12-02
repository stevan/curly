use v5.42;
package Test;
my $count = 0;
sub ok :export ($t, $n = "") { $count = $count + 1; say "Test::ok $count $t $n in ", __PACKAGE__; $t }
sub is :export ($g, $w, $n = "") { ok($g eq $w, $n) }
sub helper ($x) { $x + 1 }
1;
