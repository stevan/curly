use v5.42;
# perl makes the place a string whenever a tr is not "identical" (every
# character of the search list maps to itself, no /d, no /s, worked out on
# the expanded lists) and the string is not empty, whether or not a
# character changed (doop.c, do_trans: SvPOK_only_UTF8). An identical tr
# leaves the place alone.
my $x = 1/3;
$x =~ tr/z/y/;          # finds nothing
say $x * 3;             # perl: 0.999999999999999 (the place is "0.333333333333333")
my $y = 1/3;
$y =~ tr/0-9/0-9/;      # identical: not the proposal's count form, so it needs a place
say $y * 3;             # perl: 1
my $w = 1/3;
$w =~ tr/aa/ab/;        # identical too: a character given twice takes its first place
say $w * 3;             # perl: 1
my $d = 1/3;
$d =~ tr/z//d;          # /d: not identical, finds nothing
say $d * 3;             # perl: 0.999999999999999
my @a = (1/3);
for my $v (@a) { $a[0] =~ tr/z/y/; say $v * 3; }   # perl: 0.999999999999999
