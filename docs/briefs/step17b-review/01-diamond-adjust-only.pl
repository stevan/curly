use v5.42; use experimental 'class';
my $l = ""; sub t($s) { $l .= "$s "; 1 }
role B { ADJUST { main::t("B") } }
role L :does(B) { ADJUST { main::t("L") } }
role R :does(B) { ADJUST { main::t("R") } }
class C :does(L, R) { }
C->new; say $l;
