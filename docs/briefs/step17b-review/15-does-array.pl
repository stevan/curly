use v5.42; use experimental 'class';
role R { }
class C :does(R) { }
my @a = (C->new);
say((@a does R) ? 1 : 0);
