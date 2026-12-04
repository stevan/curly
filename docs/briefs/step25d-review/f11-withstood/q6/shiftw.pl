use v5.42;
my @q = ("a", "0", "b"); while (my Maybe[Str] $line = shift @q) { print "[$line]"; } print "\n";
