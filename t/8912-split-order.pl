# D14: the string, then the limit; a variable is read when the split runs.
use v5.42;
my $s = "a,b";
sub later () {
    $s = "x,y,z";
    return 0;
}
my @l = split /,/, $s, later();
say "@l";
