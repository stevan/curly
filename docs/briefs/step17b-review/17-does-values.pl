use v5.42; use experimental 'class';
role R { } role S { } class C :does(R) { } my $o = C->new; my $u;
say "[", ($o does R), "][", ($o does S), "][", ($u does R), "]";
