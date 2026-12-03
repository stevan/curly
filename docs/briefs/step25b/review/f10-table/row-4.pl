use v5.42;
my %h = (k => 1); my $x = $h{zz}; say defined($x) ? "defined" : "undef"; say exists $h{zz} ? "there" : "not there";
