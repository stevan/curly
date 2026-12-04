use v5.42;
for my Int $n (map { int($_) } split /,/, "1,2") { say $n }
