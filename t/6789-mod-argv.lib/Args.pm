use v5.42;
package Args;
say "module sees ", scalar(@ARGV);
shift @ARGV;
sub count() {
    return scalar(@ARGV);
}
sub home() {
    return $ENV{HOME};
}
