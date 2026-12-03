use v5.42;
# Only a '-' written as itself makes a range in a tr list (toke.c,
# scan_const: `*s != '-'` reads the source). A '-' made by an escape is a
# character, as `\-` is.
my $s = "b-z";
$s =~ tr/a\x2dz/X/;
say $s;                 # perl: bXX   (a, -, z; a range a-z would give X-X)
my $t = "b-z";
$t =~ tr/a\055z/X/;
say $t;                 # perl: bXX
my $u = "b-z";
$u =~ tr/a\N{U+2D}z/X/;
say $u;                 # perl: bXX
