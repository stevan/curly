use v5.42;
open(my $in, '<', 'lib/Setup.pm');
my $first = <$in>;
open(my $out, '>', 'made.txt');
print {$out} "written by Setup\n";
