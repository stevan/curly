use v5.42;
my %h = (k => "abc");
my     $n = length($h{k});
my     $u = length($h{zz});
say $n;
say defined($u) ? "u is defined" : "u is undef";
