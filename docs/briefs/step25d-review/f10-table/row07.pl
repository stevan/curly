use v5.42;
sub first(Maybe[Int] $n) returns Int { return 0 unless defined $n; return $n; } say first(4); say first(undef);
