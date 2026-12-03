# D354: a bracketed assignment, to a my, a variable, with an assigning operator, and to an element with =.
use v5.42;
my $s = "hello";
(my $t = $s) =~ tr/a-z/A-Z/;
say "$s $t";
my $u;
($u = $s) =~ tr/l/L/;
say $u;
($u .= "!") =~ tr/!/?/;
say $u;
my @a = (0);
($a[0] = "abc") =~ tr/a/z/;
say "@a";
my %h;
($h{k} = "xy") =~ tr/x/X/;
say $h{k};
