use v5.42;
# /c with /d and a replacement of one character: perl maps the complement
# by places, so only its first character (U+0000 here) becomes '_' and every
# other is deleted. Q8 takes a replacement of one character under /c.
my $s = "a1!b";
$s =~ tr/a-z/_/cd;
say $s;                 # perl: ab
my $t = "a1!b\0";
$t =~ tr/a-z/_/cd;
say $t;                 # perl: ab_
my $u = "x\x01!y";
$u =~ tr/\0a-z/_/cd;    # U+0000 is in the list: U+0001 is first, and becomes '_'
say $u;                 # perl: x_y
