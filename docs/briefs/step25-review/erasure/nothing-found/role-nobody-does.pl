use v5.42;
use experimental "class";
role R { method m { 1 } } class C { } my $x = C->new; say "ok";
