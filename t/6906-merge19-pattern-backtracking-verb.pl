# kind: refused
# By hand (the merge of step 19 into main): perl's backtracking verbs, which the census's pods use.
# Before the merge the compiler said 'a quantifier with nothing before it: perl does not compile it',
# which is not so: perl runs it and prints 0.
use v5.42;
say 'aaab' =~ /a+b?(*FAIL)/ ? 1 : 0;
