use v5.42;
# A readline is a Maybe[Str] to the type pass; where a list is wanted it
# reads every line (run with two lines on stdin).
sub next_line() returns Maybe[Str] { return <STDIN> }
my @r = next_line();
say scalar(@r);
