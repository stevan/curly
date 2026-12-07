use v5.42;
# A loop the generator counts, binding rt_int of its counter, to a variable
# that is no Int: its test is not proven, and faults today.
for my Bool $i (1 .. 2) { say $i; }
