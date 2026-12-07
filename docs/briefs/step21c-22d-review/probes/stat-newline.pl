use v5.42;
# the line read and not chomped: the commonest way to meet it
my $name = "nope\n";
if (-e $name) { say "yes" } else { say "no" }
say defined(-d "\n") ? "d" : "undef";
say defined(-s "a\nb") ? "d" : "undef";   # a newline inside: silent
