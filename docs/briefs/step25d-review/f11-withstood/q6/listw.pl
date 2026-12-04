use v5.42;
while (my (Maybe[Str] $line) = <STDIN>) { print "[$line]"; last }  print "\n";
