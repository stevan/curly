use v5.42;
sub h()             { return 7 }
my (    $p,     $q) = h();
say defined $q ? "q defined" : "q undef";
sub f()             { my @l = (1, "two", 3); return @l }
for my     $i (f()) { say $i }
sub u()                    { return }
my (           $z,     $y) = (u(), 4);
say defined $y ? "y defined" : "y undef";
