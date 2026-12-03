use v5.42;
sub h() returns Int { return 7 }
my (Int $p, Int $q) = h();
say defined $q ? "q defined" : "q undef";
sub f() returns Int { my @l = (1, "two", 3); return @l }
for my Int $i (f()) { say $i }
sub u() returns Maybe[Int] { return }
my (Maybe[Int] $z, Int $y) = (u(), 4);
say defined $y ? "y defined" : "y undef";
