use v5.42;
package Kept;
open(my $fh, '<', 'lib/Mid.pm');
sub more() { return <$fh>; }
my $l = <$fh>;
die "boom";
