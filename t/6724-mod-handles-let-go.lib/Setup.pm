use v5.42;
package Setup;
open(my $in, "<", "in.txt");
my $first = <$in>;
close($in);
open(my $out, ">", "made.txt");
print {$out} "written by Setup\n";
my $kept = "kept: $first";
sub kept() {
    return $kept;
}
