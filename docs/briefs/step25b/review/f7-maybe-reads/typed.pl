use v5.42;
# Two arrays whose reads may each be undef. Q2 (a) compiles the first and
# tests it; 25a's rule for Maybe (D368) refuses the second, the array Q3
# (a) tells the programmer to write.
my Int @dense = (1, 2);
my Maybe[Int] @sparse; $sparse[3] = 1;
my Int $a = $dense[9];       # compiles; faults as it runs
my Int $b = $sparse[3];      # refused? it is a Maybe[Int]
