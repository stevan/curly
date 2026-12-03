use v5.42;
# Under /s a character deleted by /d does not end a run; one left alone does.
my $s = "aba";
$s =~ tr/ab/x/ds;
say $s;                 # perl: x
my $t = "aqa";
$t =~ tr/ab/x/ds;
say $t;                 # perl: xqx
