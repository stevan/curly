use v5.42; use experimental 'class';
my $l = ""; sub t($s) { $l .= "$s "; 1 }
role B { field $b = main::t("B.f"); ADJUST { main::t("B.adj") } }
role L :does(B) { field $lf = main::t("L.f"); ADJUST { main::t("L.adj") } }
class C :does(L, B) { field $c = main::t("C.f"); ADJUST { main::t("C.adj") } }
C->new; say $l;
