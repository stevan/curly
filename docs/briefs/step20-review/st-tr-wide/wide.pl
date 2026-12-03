use v5.42;
# A tr whose table makes a character below U+0100 one past U+00FF (no /c).
# perl 5.42 answers by how it holds the string: kept as bytes (as a literal
# with nothing past U+00FF is) it gives one answer, kept as UTF-8 another,
# and the language has one string where perl has two (D24).
sub show($x) { join ",", map { sprintf "%x", ord } split //, $x }

# 1. In place: the table maps U+00E9 to U+0100 only by repeating the last
# of a shorter replacement, which op.c's test for a string that must grow
# into UTF-8 does not look at (TR_SPECIAL_HANDLING), so do_trans_invmap
# writes two bytes over one it has not read.
my $s = "caf\xe9!";
$s =~ tr/\x{2022}\x{e9}/\x{100}/;
say show($s);                                # perl: 63,61,66,100,80   (the ! is gone, U+0080 came)
my $t = "caf\xe9!";
utf8::upgrade($t);
$t =~ tr/\x{2022}\x{e9}/\x{100}/;
say show($t);                                # perl: 63,61,66,100,21

# 2. Under /s: when the string must become UTF-8 perl starts the walk again
# (`goto restart`) without forgetting what the last character mapped to, so
# the first character is squeezed against it.
my $u = "ab";
my $n = ($u =~ tr/ab/x\x{100}/s);
say length($u), " ", $n;                     # perl: 1 2   (the x is gone)
my $v = "ab";
utf8::upgrade($v);
$v =~ tr/ab/x\x{100}/s;
say length($v);                              # perl: 2
my $w = "\x0b\tx\x0b";                       # found by tr_model.py
$w =~ tr/\t-\r/\x{101}0/s;
say show($w);                                # perl: 101,78,30   (upgraded: 30,101,78,30)
