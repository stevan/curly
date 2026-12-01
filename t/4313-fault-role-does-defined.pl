# kind: fault
use v5.42;
use experimental 'class';
role R { field $n :param = 0; method parts { return (1, 2) } method n { $n } }
class C :does(R) { field @a = (1, 2); method go { for my $v (@a) { $self->grow; last } return } method grow { push @a, 3 } }
say(1);
my $o = C->new;
say((defined $o does R) ? 1 : 0);
say(2);
