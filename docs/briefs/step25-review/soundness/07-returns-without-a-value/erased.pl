use v5.42;
sub nothing()             { return; }
sub empty()             { }
sub last_is_a_my()             { my $s = "str"; }
sub pair()             { return (1.5, 2); }
my     $a1 = nothing();
my     $a2 = empty();
my     $a3 = last_is_a_my();
my (    $a4) = pair();
say defined($a1) ? "a1 defined" : "a1 undef";
say defined($a2) ? "a2 defined" : "a2 undef";
say $a3;
say $a4;
