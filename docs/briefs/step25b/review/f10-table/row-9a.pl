use v5.42;
my @a = (3, 1, 2); for my Int $n (sort { $a <=> $b } @a) { say $n } for my Int $n (reverse @a) { say $n } for my Int $n (grep { $_ > 1 } @a) { say $n } my %h = (a => 1); for my Int $n (values %h) { say $n }
