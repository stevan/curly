# kind: refused
# D330.
use v5.42;
for (qw(a)) {
    my $f = sub () { lc };
    say $f->();
}
