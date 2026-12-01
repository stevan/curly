use v5.42; use experimental 'class';
role B { } role L :does(B) { } class P :does(L) { } class C :isa(P) { }
my $c = C->new; say(($c does B) ? 1 : 0, ($c does L) ? 1 : 0);
