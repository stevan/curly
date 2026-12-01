# The order of construction through roles (T799; D332, D336): perl's two
# passes, every field and then every ADJUST, class by class from the root;
# in the first a class's roles' fields before its own, a role's sub-roles'
# before the role's; in the second a class's own ADJUSTs first, then its
# roles', a role's before its sub-roles'. A role reached by two paths is
# composed once, where the first path reaches it (T813, the mended roles
# perl), and so is a :param of it (T800). A parameter is copied at its
# field's turn (T427), a role's too.
use v5.42;
use experimental 'class';
my $log = "";
sub note($what) {
    $log .= "$what ";
    return 1;
}
sub show() {
    say $log;
    $log = "";
}

role Y { ADJUST { main::note("Y") } field $fy = main::note("Y.f"); }
role X :does(Y) { ADJUST { main::note("X") } field $fx = main::note("X.f"); }
role Z { ADJUST { main::note("Z") } field $fz = main::note("Z.f"); }
role A :does(X, Z) { ADJUST { main::note("A") } field $fa = main::note("A.f"); }
class Deep :does(A) { ADJUST { main::note("C") } }
Deep->new;
show();

role RP { field $rp = main::note("RP.f"); ADJUST { main::note("RP.adj") } }
role RC { field $rc = main::note("RC.f"); ADJUST { main::note("RC.adj") } }
class P :does(RP) { field $p = main::note("P.f"); ADJUST { main::note("P.adj") } }
class C :isa(P) :does(RC) { field $c = main::note("C.f"); ADJUST { main::note("C.adj") } }
C->new;
show();

role One { field $f1 = main::note("One.f"); ADJUST { main::note("One.adj") } }
role Two { field $f2 = main::note("Two.f"); ADJUST { main::note("Two.adj") } }
class Both :does(Two, One) { field $fb = main::note("Both.f"); ADJUST { main::note("Both.adj1") } ADJUST { main::note("Both.adj2") } }
Both->new;
show();

# The diamond, and a role named beside its own sub-role: once.
role Shared { field $fs = main::note("S.f"); ADJUST { main::note("S.adj") } method shared_count { $fs } }
role Left :does(Shared) { field $fl = main::note("L.f"); ADJUST { main::note("L.adj") } }
role Right :does(Shared) { field $fr = main::note("R.f"); ADJUST { main::note("R.adj") } }
class Diamond :does(Left, Right) { field $fd = main::note("D.f"); ADJUST { main::note("D.adj") } }
my $dm = Diamond->new;
show();
say $dm->shared_count;
class Beside :does(Left, Shared) { }
Beside->new;
show();

# A diamond's counter is one field, whichever path's method moves it.
role Tally { field $n = 0; method inc { ++$n } }
role ByLeft :does(Tally) { method left { $self->inc } }
role ByRight :does(Tally) { method right { $self->inc } }
class Tallied :does(ByLeft, ByRight) { }
my $ty = Tallied->new;
$ty->left;
say $ty->right;

# A diamond's :param is one parameter (T800).
role Valued { field $value :param :reader; }
role VL :does(Valued) { }
role VR :does(Valued) { }
class Val :does(VL, VR) { }
say Val->new(value => 7)->value;

# A parameter copied at its field's turn, after the defaults above it,
# a role's field's default among them.
my $v = "old";
sub change() {
    $v = "new";
    return 1;
}
role Changer { field $ch = main::change(); }
class Reads :does(Changer) { field $x :param :reader; }
say Reads->new(x => $v)->x;

# An ADJUST of a role reads its fields, and the class's sees its own.
role Area {
    field $w :param;
    field $h :param;
    field $area = 0;
    ADJUST { $area = $w * $h }
    method area { $area }
}
class Window :does(Area) {
    field $title :param;
    field $line;
    ADJUST { $line = "$title" }
    method line { $line }
}
my $wn = Window->new(title => "Main", w => 8, h => 6);
say $wn->line, " ", $wn->area;
