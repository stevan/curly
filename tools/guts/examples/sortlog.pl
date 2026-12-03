use v5.42;
my @s = sort { say "compare $a $b"; $a <=> $b } (3, 1, 2);
say "@s";
