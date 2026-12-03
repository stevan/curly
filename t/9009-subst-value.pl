# D355: an expression, where one value or a list is wanted; in a test, a loop, a sub, a list.
use v5.42;
my $s = "--x";
if ($s =~ s/^-//) {
    say "yes $s";
}
my $t = "a    b";
while ($t =~ s/  / /) { }
say $t;
my $n = 1234567;
while ($n =~ s/^(\d+)(\d{3})/$1,$2/) { }
say $n;
my $u = "ab";
my $what = ($u =~ s/a/x/) ? "changed" : "not";
say "$what $u";
my $v = "aaa";
my @l = (1, $v =~ s/a/b/g, 2);
say "@l";
sub g ($x) {
    my $c = $x;
    return $c =~ s/a/b/g;
}
say g("aaa");
my $p = "aXbXc";
my @parts;
push @parts, $p =~ s/X/-/gr;
say "@parts";
my $x = "a";
my $y = ($x =~ s/a/b/) . $x;
say $y;
my $two = "aa";
my $sum = ($two =~ s/a/b/) + ($two =~ s/a/b/);
say "$sum $two";
say(("aaa" =~ s/a/b/gr));
my $m = "aaa";
say(($m =~ s/a/b/g));
