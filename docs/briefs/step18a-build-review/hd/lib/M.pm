use v5.42;
package M;
open(my $fh, "<", "main.pl") or die "no";
my $l = <$fh>;
chomp $l;
sub first() { return $l; }
1;
