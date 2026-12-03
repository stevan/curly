# T891, T919: assigned to a list of scalars, a split with no limit, or 0, has one more than their number; not with an array, another item, a slice.
use v5.42;
sub show (@l) {
    return join("|", map { defined($_) ? "[$_]" : "u" } @l);
}
my ($a1, $b1, $c1) = split /,/, "a,b,,,";
say show($a1, $b1, $c1);
my ($p, undef, $r) = split /,/, "a,b,,,";
say show($p, $r);
my @x;
($x[0], $x[1], $x[2]) = split /,/, "a,b,,,";
say show(@x);
my %h;
($h{a}, $h{b}, $h{c}) = split /,/, "a,b,,,";
say show(@h{"a", "b", "c"});
my ($s, $t, $u) = (split /,/, "a,b,,,");
say show($s, $t, $u);
my ($d, $e, $f) = ((split /,/, "a,b,,,"));
say show($d, $e, $f);
my ($g, $i, $j) = split /,/, "a,b,,,", 0;
say show($g, $i, $j);
my ($k, $m) = split //, "ab";
say show($k, $m);
my ($q, $w, $z) = split //, "ab";
say show($q, $w, $z);
my ($head, @rest) = split /,/, "a,b,,";
say show($head, @rest);
my ($v1, $v2, $v3) = (split(/,/, "a,,,"), "z");
say show($v1, $v2, $v3);
my ($y1, $y2) = (split /,/, "a,,,")[0, 1];
say show($y1, $y2);
my %g;
@g{"a", "b"} = split /,/, "a,,,";
say show(@g{"a", "b"});
my ($n1, $n2, $n3) = split /,/, "a,b,c,d", 2;
say show($n1, $n2, $n3);
