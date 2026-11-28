# kind: fault
# stdin: 1\n2\n3\n
# By hand (the merge of step 21 into main): a sub called for nothing that gives back (<STDIN>) x N.
# perl reads one line and repeats it as a string (T521); main's D245 faults a (LIST) x N given back
# to a call for nothing, before any of it is worked out, so no line is read.
use v5.42;
sub repeated() { return (<STDIN>) x 3 }
say "before";
repeated();
say "after";
