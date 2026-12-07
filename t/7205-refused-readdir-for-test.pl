# kind: refused
# perl tests it with defined.
use v5.42;
opendir(my $d, ".") or die "no\n";
for (my $k = 0; my $n = readdir($d); $k++) {
    say $n;
}
