use v5.42;
my $c = 0;
while (my Str $l = <STDIN>) { $c++; print "[$l]"; }
say "";
while (defined(my Str $l = <STDIN>)) { $c++; }
say $c;
