# T927: under /r the new string, or the value as it is when nothing matched, a number still; any one value on the left.
use v5.42;
my $s = "abc";
my $r = $s =~ s/b/[$&]/r;
say "$r $s";
my $z = 1 / 3;
my $c = $z =~ s/z/y/r;
say $c * 3;
my $w = 0.1 + 0.2;
my $q = $w =~ s/z/y/r;
say $q == 0.3 ? "same" : "not";
my $n = 12;
say $n =~ s/1/x/r;
say "abc" =~ s/b/B/r;
say "a.b" =~ s/\./::/gr =~ s/a/A/r;
sub f ($x) {
    return $x =~ s/a/b/r;
}
say f("cat");
my @l = ("a b", "c d");
say join("|", map { s/ /_/r } @l);
my @t = map { s/^\s+|\s+$//gr } ("  a ", " b");
say join("|", @t);
for ("abc") {
    my $u = s/b/X/r;
    say "$u $_";
}
my $v = "Hello, World";
say $v =~ s/[aeiou]//gir;
