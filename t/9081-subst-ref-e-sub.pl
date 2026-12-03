# kind: refused
# perl makes a sub that reads $1 when it is called (T926).
use v5.42;
my @f;
my $s = "ab";
$s =~ s{(.)}{push(@f, sub { $1 }) ? "x" : "y"}ge;
