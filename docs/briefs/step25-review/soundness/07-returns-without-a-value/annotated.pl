use v5.42;
sub nothing() returns Int { return; }
sub empty() returns Int { }
sub last_is_a_my() returns Int { my $s = "str"; }
sub pair() returns Int { return (1.5, 2); }
my Int $a1 = nothing();
my Int $a2 = empty();
my Int $a3 = last_is_a_my();
my (Int $a4) = pair();
say defined($a1) ? "a1 defined" : "a1 undef";
say defined($a2) ? "a2 defined" : "a2 undef";
say $a3;
say $a4;
