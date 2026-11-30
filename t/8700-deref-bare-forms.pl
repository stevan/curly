# D330: every dereference without braces, each the arrow form perl reads it as.
use v5.42;
my $r = [3, 1, 2];
my $h = {b => 2, a => 1};
my $x = "x";
my $s = \$x;
say "@$r";
say scalar @$r;
say $#$r;
say $$r[1];
say join ",", sort @$r;
say join ",", reverse @$r;
say join ",", @$r[0, 1];
say join ",", map { "$_=$$h{$_}" } sort keys %$h;
say join ",", @$h{qw(a b)};
say $$s . "y";
say "<$$s> $$r[0] @$r[1, 2] $#$r $$h{a}";
