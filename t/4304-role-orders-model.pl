# model: t/models/obj.py
use v5.42;
use experimental 'class';
my $log = "";
sub note($what) {
    $log .= "$what ";
    return 1;
}
role Ka {
    field $fKa = main::note("Ka.f");
    ADJUST { main::note("Ka") }
}
role Kb :does(Ka) {
    field $fKb = main::note("Kb.f");
    ADJUST { main::note("Kb") }
}
role Kc :does(Kb) {
    field $fKc = main::note("Kc.f");
    ADJUST { main::note("Kc") }
}
class KC :does(Kc) {
    field $fKC = main::note("KC.f");
    ADJUST { main::note("KC") }
}
role Db {
    field $fDb = main::note("Db.f");
    ADJUST { main::note("Db") }
}
role Dl :does(Db) {
    field $fDl = main::note("Dl.f");
    ADJUST { main::note("Dl") }
}
role Dr :does(Db) {
    field $fDr = main::note("Dr.f");
    ADJUST { main::note("Dr") }
}
class DC :does(Dl, Dr) {
    field $fDC = main::note("DC.f");
    ADJUST { main::note("DC") }
}
class DE :does(Dl, Db) {
    field $fDE = main::note("DE.f");
    ADJUST { main::note("DE") }
}
role Wa {
    field $fWa = main::note("Wa.f");
    ADJUST { main::note("Wa") }
}
role Wb {
    field $fWb = main::note("Wb.f");
    ADJUST { main::note("Wb") }
}
role Wc {
    field $fWc = main::note("Wc.f");
    ADJUST { main::note("Wc") }
}
class WC :does(Wc, Wa, Wb) {
    field $fWC = main::note("WC.f");
    ADJUST { main::note("WC") }
}
role Py {
    field $fPy = main::note("Py.f");
    ADJUST { main::note("Py") }
}
role Px :does(Py) {
    field $fPx = main::note("Px.f");
    ADJUST { main::note("Px") }
}
role Pq {
    field $fPq = main::note("Pq.f");
    ADJUST { main::note("Pq") }
}
role Pz :does(Pq) {
    field $fPz = main::note("Pz.f");
    ADJUST { main::note("Pz") }
}
role Pw :does(Pq) {
    field $fPw = main::note("Pw.f");
    ADJUST { main::note("Pw") }
}
class PP :does(Px) {
    field $fPP = main::note("PP.f");
    ADJUST { main::note("PP") }
}
class PC :isa(PP) :does(Pz, Pw) {
    field $fPC = main::note("PC.f");
    ADJUST { main::note("PC") }
}
role Tb {
    field $fTb = main::note("Tb.f");
    ADJUST { main::note("Tb") }
}
role Tm :does(Tb) {
    field $fTm = main::note("Tm.f");
    ADJUST { main::note("Tm") }
}
role Tn :does(Tb) {
    field $fTn = main::note("Tn.f");
    ADJUST { main::note("Tn") }
}
role Tl :does(Tm) {
    field $fTl = main::note("Tl.f");
    ADJUST { main::note("Tl") }
}
role Tr :does(Tn) {
    field $fTr = main::note("Tr.f");
    ADJUST { main::note("Tr") }
}
class TC :does(Tl, Tr) {
    field $fTC = main::note("TC.f");
    ADJUST { main::note("TC") }
}
$log = "";
KC->new;
say $log;
$log = "";
DC->new;
say $log;
$log = "";
DE->new;
say $log;
$log = "";
WC->new;
say $log;
$log = "";
PP->new;
say $log;
$log = "";
PC->new;
say $log;
$log = "";
TC->new;
say $log;
