use v5.42;
# HOLE. `OP=` makes the element, undef, before its right side runs
# (rt_helem_make, rt_elem_make); a die on the right leaves it there.
sub risky { die "no\n" }
my     %count;
my     @a;
try { $count{k} += risky(); } catch ($e) { }
try { $a[0] += risky(); } catch ($e) { }        # index 0 of an empty array: no hole by Q3
say exists $count{k} ? "k is there" : "k is not there";
say defined $count{k} ? "defined" : "undef";
say scalar(@a), " element(s), ", defined $a[0] ? "defined" : "undef";
for my     $v (values %count) { say "an Int: ", defined $v ? $v : "undef" }
