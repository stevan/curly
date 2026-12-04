use v5.42;
sub take(Int $x) returns Int { return $x; }
my @r = map { my Maybe[Int] $v = $_ > 1 ? $_ : undef; defined $v ? take($v) : 0 } 1, 2, 3;
say "@r";
my @g = grep { my Maybe[Int] $v = $_ > 1 ? $_ : undef; if (defined $v) { my Int $n = $v; say $n; } defined $v } 1, 2, 3;
my @s = sort { my Maybe[Int] $v = $a; my Int $n = defined $v ? $v : 0; $n <=> $b } 3, 1, 2;
say "@g @s";
try { my Maybe[Int] $v = 3; die "x\n" unless defined $v; my Int $n = $v; say $n; die "y\n"; }
catch ($e) { my Maybe[Int] $v = 4; if (defined $v) { my Int $n = $v; say $n; } }
for my Maybe[Int] $v (1, undef, 3) { next unless defined $v; my Int $n = $v; say $n; }
for my Maybe[Int] $v (1, undef, 3) { my Int $n = defined $v ? $v : -1; say $n; }
