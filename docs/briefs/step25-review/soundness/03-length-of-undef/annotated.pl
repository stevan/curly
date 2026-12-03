use v5.42;
my %h = (k => "abc");
my Int $n = length($h{k});
my Int $u = length($h{zz});
say $n;
say defined($u) ? "u is defined" : "u is undef";
