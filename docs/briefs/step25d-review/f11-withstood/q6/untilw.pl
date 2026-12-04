use v5.42;
my $c = 0; until (my Maybe[Str] $line = <STDIN>) { print defined($line) ? "[$line]" : "undef"; last if $c++ > 2; } print "\n";
