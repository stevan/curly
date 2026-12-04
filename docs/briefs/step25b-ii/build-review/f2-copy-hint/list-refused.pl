use v5.42;
my Int @i = (1); my Str @s = ("a");
my ArrayRef[Int] $x = \@i; my ArrayRef[Str] $y = \@s;
($x, $y) = ($y, $x);
say "@$x @$y";
