# kind: refused
# A narrowing does not go into a sub written in the region (D394).
use v5.42;
my Maybe[Int] $m = 3;
if (defined $m) {
    my $f = sub { my Int $n = $m; return $n; };
}
