use v5.42;
package Hold;
my @keep;
sub slurp1($p) { open(my $fh, '<', $p); my $l = <$fh>; push @keep, $fh; return $l; }
