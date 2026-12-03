# D358, T911: /r makes a new string, a string even when nothing changed, and leaves its subject; from a constant, a number; one after another.
use v5.42;
my $s = "abc";
my $r = $s =~ tr/a-c/A-C/r;
say "$s $r";
say "abcabc" =~ tr/a/b/r;
my $x = 1/3;
my $y = $x =~ tr/z/y/r;
say $x * 3, " ", $y * 3;
my $c = "Cats";
say $c =~ tr/C/R/r =~ tr/t/p/r;
my @u = map { tr/a-z/A-Z/r } ("ab", "cd");
say "@u";
say "aabb" =~ tr/a//sr;
