use v5.42;
# The case Q1 means: Int is under the declared type, and nothing writes $i.
for my Int $i (1 .. 3) { say $i * 2; }
