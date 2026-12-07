# kind: refused
# perl stores each name in its global $_, tested with defined.
use v5.42;
opendir(my $d, ".") or die "no\n";
while (readdir($d)) {
    say "one";
}
