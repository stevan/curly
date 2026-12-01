use v5.42; use experimental 'class';
my $l = ""; sub t($s) { $l .= "$s "; 1 }
role B { field $b = main::t("B.f"); ADJUST { main::t("B.a") } }
role L :does(B) { }
class P :does(L) { }
class C :isa(P) :does(B) { }
C->new; say $l;
