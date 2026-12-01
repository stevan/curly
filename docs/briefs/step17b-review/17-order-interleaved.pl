use v5.42; use experimental 'class';
my $l = ""; sub t($s) { $l .= "$s "; 1 }
role R { ADJUST { main::t("R.a1") } field $a = main::t("R.f1"); ADJUST { main::t("R.a2") } field $b = main::t("R.f2"); }
class C :does(R) { ADJUST { main::t("C.a1") } field $c = main::t("C.f"); ADJUST { main::t("C.a2") } }
C->new; say $l;
