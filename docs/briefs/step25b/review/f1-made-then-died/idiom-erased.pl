use v5.42;
# The other horn: if making the element counts as a store of undef, this
# faults at the first word, and it is the commonest line a typed hash has.
my     %count;
$count{$_}++ for qw(a b a);
$count{c} += 5;
say join " ", map { "$_=$count{$_}" } sort keys %count;
