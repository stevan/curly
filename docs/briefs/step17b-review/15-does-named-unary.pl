use v5.42; use experimental 'class';
role R { }
class C :does(R) { }
my $o = C->new;
say((ref $o does R) ? "y" : "n");
say((defined $o does R) ? "y" : "n");
