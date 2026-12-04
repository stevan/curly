use v5.42;
my Int $n = 3; my $f = sub { $n = "str" }; $f->(); say defined($n) ? "n=$n" : "undef";
