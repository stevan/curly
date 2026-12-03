use v5.42;
# $1 in a sub made inside an /e replacement. The rules accept it: one
# expression, no ';' or 'my', no match of its own, the place unchanged.
# perl reads $1 when the sub is called, from whatever match is current
# then; a build that gives the sub "the match it is on" when it was made
# prints a, a and a.
my $s = "ab";
my @f;
$s =~ s{(.)}{push(@f, sub { $1 }) ? "x" : "y"}ge;
say $s;
say join ",", map { $_->() } @f;    # b,b: the last match of the s///g
my $t = "q";
$t =~ s{(q)}{$f[0]->()}e;
say $t;                              # q: the match it is called from
