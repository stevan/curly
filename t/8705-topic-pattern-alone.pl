# D330: a pattern alone matches $_.
use v5.42;
for ("ab") {
    say "m" if /b/;
    say "n" unless !/a/;
    say /z/ ? 1 : 0;
}
say join " ", grep /a/, qw(a b ab);
my @n = map { /(\d+)/ } qw(a1 b22);
say "@n";
for ("a1b2") {
    my @d = /(\d)/g;
    say "@d";
}
