# A store through an undef variable whose type holds the container made is as it was (T956).
use v5.42;
my Maybe[ArrayRef] $list;
$list->[1] = "b";
push @$list, "c";
my Maybe[HashRef] $index;
$index->{k}{deep} = 1;
my ArrayRef $made = $list // [];
say scalar(@$made), " ", join(",", sort keys %$index);
