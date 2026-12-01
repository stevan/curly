use v5.42; use experimental 'class';
my $l = ""; sub t($s) { $l .= "$s "; 1 }
role SP { field $s = main::t("SP.f"); ADJUST { main::t("SP.a") } }
role RP :does(SP) { field $r = main::t("RP.f"); ADJUST { main::t("RP.a") } }
class P :does(RP) { field $p = main::t("P.f"); ADJUST { main::t("P.a") } }
role RC { field $rc = main::t("RC.f"); ADJUST { main::t("RC.a") } }
class C :isa(P) :does(RC) { field $c = main::t("C.f"); ADJUST { main::t("C.a") } }
C->new; say $l;
