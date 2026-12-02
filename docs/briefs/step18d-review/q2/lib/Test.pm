use v5.42;
package Test;
say "Test loads";
sub ok :export ($t, $n = "") { say "Test::ok $t $n"; $t }
sub is :export ($t, $n = "") { say "Test::is $t $n"; $t }
1;
