# D330: a builtin with nothing where its argument would be reads $_.
use v5.42;
say for qw(a b);
print for qw(c d);
print "\n";
say map { ucfirst lc } qw(aB cD);
say join ",", map { length } qw(a bb);
for (qw(ab)) {
    say uc;
    say(lc);
    my @x = (ucfirst, 1);
    say "@x";
    print;
    print "\n";
}
for (undef, 1) {
    say "undefined" unless defined;
}
say join ",", map { sqrt } 4, 9;
say join ",", map { abs } -1, 2;
say join ",", map { int } 2.5, -2.5;
say join ",", map { hex } "ff";
say join ",", map { oct } "10";
say join ",", map { ord } "A";
say join ",", map { chr } 66;
say join ",", map { quotemeta } "a.b";
say join ",", map { lcfirst } "AB";
say join ",", map { ref } [1], {};
say join ",", map { exp } 0;
say join ",", map { log } 1;
say join ",", map { sin } 0;
say join ",", map { cos } 0;
my @t = map { [lc] } qw(X);
say $t[0][0];
