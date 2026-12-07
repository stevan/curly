use v5.42;
# The fault moves: today at the sub's way out, with Q2 at the hash.
sub has_x($s) returns Bool { return $s =~ /x/ }
my %h = (k => has_x("y"), j => 1);
say join(",", sort keys %h);
