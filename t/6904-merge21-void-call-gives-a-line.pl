# stdin: 1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n11\n12\n13\n14\n15\n16\n17\n18\n19\n20\n21\n22\n23\n24\n25\n26\n27\n28\n29\n30\n
# By hand, with perl's answers (the merge of step 21 into main, T720): a sub called for nothing that
# gives back a line read reads one line, as T521 has it, through every shape D245's code for a call for
# nothing reaches: a list, a branch of ? :, the right of || and //, beside an array, and a sort's list,
# which perl works out whole though it skips the sort. On the merged tree a plain `return <STDIN>`
# called for nothing read every line that was left.
use v5.42;
my @a = (1);
sub plain() { return <STDIN> }
sub beside() { return (@a, <STDIN>) }
sub chosen($c) { return $c ? (<STDIN>, 9) : (<STDIN>, <STDIN>) }
sub other($c) { return $c || (<STDIN>, 8) }
sub undefined($c) { return $c // (7, <STDIN>) }
sub sorted() { return (<STDIN>, sort <STDIN>) }
sub show() { my $l = <STDIN>; print defined($l) ? $l : "undef\n"; }
plain(); show();
beside(); show();
chosen(1); show();
chosen(0); show();
other(0); show();
other(1); show();
undefined(undef); show();
sorted(); show();
