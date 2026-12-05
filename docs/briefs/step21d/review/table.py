# --- roots: what perl keeps that is no variable in scope ---
p('file-level-unused', '''
my $fh = mk("f");
''')
p('file-level-block', '''
{ my $fh = mk("f"); }
''')
p('named-sub-captures-block-var', '''
{
    my $fh = mk("f");
    sub get() { return $fh; }
}
''')
p('named-sub-captures-file-var-undef', '''
my $h = { fh => mk("f") };
sub get() { return $h; }
$h = undef;
''')
p('temp-same-statement', '''
sub ig($x) { return 1; }
my @r = (ig(mk("f")), -s "f");
say "size $r[1]";
''', tail='')
p('temp-same-statement-2', '''
sub ig($x) { return 7; }
my $r = ig(mk("f")) + (-s "f");
say "sum $r";
''', tail='')
p('state-var', '''
sub keep($x) { state $k = $x; return 1; }
keep(mk("f"));
''')
p('default-arg', '''
sub d($x = mk("f")) { return 1; }
d();
''')
p('dollar-underscore', '''
for (mk("f")) { my $k = 1; }
''')
p('underscore-assigned', '''
$_ = mk("f");
$_ = undef;
''')
p('underscore-kept', '''
sub w() { $_ = mk("f"); return 1; }
w();
''')
p('foreach-closure-alias', '''
sub w() {
    my @l = ({ fh => mk("f") });
    my @subs;
    for my $h (@l) { push(@subs, sub () { return $h; }); }
    $l[0] = undef;
    my $n = -s "f";
    say "size $n";
    return scalar(@subs);
}
w();
''', tail='')
# --- closures ---
p('closure-inner-never-made', '''
sub w() {
    my $h = { fh => mk("f") };
    my $outer = sub () { if (0) { my $in = sub () { return $h; }; } return 1; };
    $h->{o} = $outer;
    return 1;
}
w();
''')
p('closure-two-share-scope', '''
sub w() {
    my $h = { };
    my $fh = mk("f");
    my $one = sub () { return $h; };
    my $two = sub () { return $fh; };
    $h->{one} = $one;
    return 1;
}
w();
''')
p('closure-two-share-scope-2', '''
sub w() {
    my $h = { };
    my $fh = mk("f");
    my $two = sub () { return $fh; };
    my $one = sub () { return $h; };
    $h->{one} = $one;
    return $two;
}
my $t = w();
$t = undef;
''')
p('closure-loop', '''
sub w() {
    my @subs;
    for my $i (1 .. 3) {
        my $fh = $i == 2 ? mk("f") : undef;
        my $me;
        $me = sub () { my $x = $me; return $fh; };
        push(@subs, $me);
    }
    return 1;
}
w();
''')
p('closure-recursive-my', '''
sub w() {
    my $fh = mk("f");
    my $fact;
    $fact = sub ($n) { return $n < 2 ? 1 : $n * $fact->($n - 1); };
    my $r = $fact->(3);
    my $hold = sub () { return [$fh, $fact]; };
    return $r;
}
w();
''')
p('closure-recursive-holds', '''
sub w() {
    my $fh = mk("f");
    my $fact;
    $fact = sub ($n) { my $k = $fh; return $n < 2 ? 1 : $n * $fact->($n - 1); };
    return $fact->(3);
}
w();
''')
p('closure-sub-current', '''
use feature "current_sub";
sub w() {
    my $fh = mk("f");
    my $fact = sub ($n) { my $k = $fh; return $n < 2 ? 1 : $n * __SUB__->($n - 1); };
    return $fact->(3);
}
w();
''')
p('closure-captures-param', '''
sub w($fh) {
    my $f;
    $f = sub () { return $f; };
    return 1;
}
w(mk("f"));
''')
p('closure-captures-param-2', '''
sub w($fh) {
    my $f;
    $f = sub () { my $k = $f; return $fh; };
    return 1;
}
w(mk("f"));
''')
p('closure-var-reassigned', '''
sub w() {
    my $x = { fh => mk("f") };
    my $f;
    $f = sub () { my $k = $f; return $x; };
    $x = undef;
    return 1;
}
w();
''')
p('closure-var-assigned-after', '''
sub w() {
    my $x;
    my $f;
    $f = sub () { my $k = $f; return $x; };
    $x = mk("f");
    return 1;
}
w();
''')
p('closure-called-sets', '''
sub w() {
    my $x;
    my $f;
    $f = sub ($v) { my $k = $f; $x = $v; return 1; };
    $f->(mk("f"));
    return 1;
}
w();
''')
p('closure-arg-not-kept', '''
sub w() {
    my $f;
    $f = sub ($v) { my $k = $f; return 1; };
    $f->(mk("f"));
    return 1;
}
w();
''')
p('closure-local-in-cyclic', '''
sub w() {
    my $f;
    $f = sub () { my $k = $f; my $fh = mk("f"); return 1; };
    $f->();
    return 1;
}
w();
''')
# --- scalar references ---
p('sref-self', '''
sub w() {
    my $fh = mk("f");
    my $x;
    $x = [\\$x, $fh];
    return 1;
}
w();
''')
p('sref-to-holder', '''
sub w() {
    my $fh = mk("f");
    my $r = \\$fh;
    my $c = { r => $r };
    $c->{self} = $c;
    return 1;
}
w();
''')
p('sref-var-in-cycle', '''
sub w() {
    my $fh = mk("f");
    my $x;
    $x = \\$x;
    return 1;
}
w();
''')
p('sref-chain-cycle', '''
sub w() {
    my $fh = mk("f");
    my $x = $fh;
    my $y = \\$x;
    $x = [$y, $fh];
    return 1;
}
w();
''')
p('sref-ref-of-ref', '''
sub w() {
    my $fh = mk("f");
    my $r = \\\\$fh;
    return 1;
}
w();
''')
p('sref-element', '''
sub w() {
    my @a = (mk("f"));
    my $r = \\$a[0];
    my $c = { r => $r };
    $c->{self} = $c;
    @a = ();
    return 1;
}
w();
''')
p('sref-hash-element', '''
sub w() {
    my %h = (fh => mk("f"));
    my $r = \\$h{fh};
    my $c = { r => $r };
    $c->{self} = $c;
    delete $h{fh};
    return 1;
}
w();
''')
p('sref-my-anon', '''
sub w() {
    my $r = \\my $x;
    $x = { fh => mk("f"), r => $r };
    return 1;
}
w();
''')
# --- exceptions ---
p('die-cycle-value', '''
sub w() {
    try {
        my $h = { fh => mk("f") };
        $h->{self} = $h;
        die $h;
    } catch ($e) {
        my $k = 1;
    }
    return 1;
}
w();
''')
p('die-unwinds-cycle', '''
sub inner() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    die "oops\\n";
}
sub w() {
    try { inner(); } catch ($e) { my $k = 1; }
    return 1;
}
w();
''')
p('die-unwinds-plain', '''
sub inner() {
    my $h = { fh => mk("f") };
    die "oops\\n";
}
sub w() {
    try { inner(); } catch ($e) { my $k = 1; }
    return 1;
}
w();
''')
p('die-rethrown', '''
sub w() {
    try {
        try { die { fh => mk("f") }; } catch ($e) { die $e; }
    } catch ($e2) { my $k = 1; }
    return 1;
}
w();
''')
p('die-in-catch-measures', '''
sub w() {
    try {
        die { fh => mk("f") };
    } catch ($e) {
        $e = undef;
        my $n = -s "f";
        say "size $n";
    }
    return 1;
}
w();
''', tail='')
p('die-value-kept-after', '''
my $kept;
sub w() {
    try { die { fh => mk("f") }; } catch ($e) { $kept = 1; }
    return 1;
}
w();
''')
p('die-arg-live-in-callers', '''
sub thrower($h) { die "x\\n"; }
sub w() {
    try { thrower({ fh => mk("f") }); } catch ($e) { my $k = 1; }
    return 1;
}
w();
''')
p('die-uncaught-held', '''
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return 1;
}
w();
die "stop\\n";
''', tail='')
p('exit-held', '''
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return 1;
}
w();
exit(3);
''', tail='')
p('fault-held', '''
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return 1;
}
w();
my $z = 0;
my $q = 1 / $z;
''', tail='')
# --- map, grep, sort ---
p('map-makes-cycles', '''
sub w() {
    my @l = map { my $h = { fh => $_ == 2 ? mk("f") : undef }; $h->{self} = $h; 1 } (1, 2, 3);
    return scalar(@l);
}
w();
''')
p('grep-temp', '''
sub w() {
    my @l = grep { defined($_->{fh}) } ({ fh => mk("f") });
    @l = ();
    return 1;
}
w();
''')
p('sort-holds', '''
sub w() {
    my @l = sort { $a->{k} <=> $b->{k} } ({ k => 2, fh => mk("f") }, { k => 1 });
    @l = ();
    return 1;
}
w();
''')
p('splice-out', '''
sub w() {
    my @l = (1, { fh => mk("f") }, 3);
    my $c = { l => \\@l };
    $c->{self} = $c;
    splice(@l, 1, 1);
    return 1;
}
w();
''')
p('pop-out-of-cycle', '''
sub w() {
    my @l = (mk("f"));
    push(@l, \\@l);
    pop(@l);
    pop(@l);
    return 1;
}
w();
''')
p('slice-copy', '''
sub w() {
    my %h = (fh => mk("f"), k => 1);
    my @v = @h{"fh", "k"};
    my $c = { v => \\@v };
    $c->{self} = $c;
    @v = ();
    return 1;
}
w();
''')
p('hash-overwrite-in-cycle', '''
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    $h->{fh} = undef;
    return 1;
}
w();
''')
p('closed-in-cycle', '''
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    close($h->{fh});
    return 1;
}
w();
''')
p('closed-in-cycle-reopen', '''
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    close($h->{fh});
    return 1;
}
w();
my $n = -s "f";
say "size $n";
open(my $g, ">", "f") or die "no\\n";
print $g "AB";
close($g);
open(my $in, "<", "f") or die "no\\n";
my $l = <$in>;
say "read [$l]";
''', tail='')
p('reopened-in-cycle', '''
sub w() {
    my $fh = mk("g");
    my $h = { fh => $fh };
    $h->{self} = $h;
    open($fh, ">", "f") or die "no\\n";
    print $fh "hello";
    return 1;
}
w();
my $n = -s "g";
say "g $n";
''')
# --- the cycle swept before what it holds is dropped ---
p('swept-cycle-no-collection', '''
sub tie_to($leaf) {
    my $c = { leaf => $leaf };
    $c->{self} = $c;
    return 1;
}
my $leaf = { fh => mk("f") };
tie_to($leaf);
$leaf = undef;
''')
p('swept-cycle-handle-later', '''
sub tie_to($leaf) {
    my $c = { leaf => $leaf };
    $c->{self} = $c;
    return 1;
}
my $leaf = { };
tie_to($leaf);
for my $i (1 .. 4) { my $big = "x" x 1000000; }
$leaf->{fh} = mk("f");
$leaf = undef;
''')
p('swept-cycle-closure', '''
sub w($fh) {
    my $f;
    $f = sub () { my $k = $f; return $fh; };
    return 1;
}
my $fh = mk("f");
w($fh);
for my $i (1 .. 4) { my $big = "x" x 1000000; }
$fh = undef;
''')
p('swept-cycle-returned', '''
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return $h->{fh};
}
my $fh = w();
for my $i (1 .. 4) { my $big = "x" x 1000000; }
$fh = undef;
''')
p('swept-cycle-read', '''
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return $h->{fh};
}
my $fh = w();
for my $i (1 .. 4) { my $big = "x" x 1000000; }
$fh = undef;
open(my $in, "<", "f") or die "no\\n";
my $l = <$in>;
say defined($l) ? "read [$l]" : "read nothing";
''', tail='')
# --- the value of a die inside its catch ---
p('catch-var-dropped', '''
sub w() {
    try { die { fh => mk("f") }; } catch ($e) {
        $e = undef;
        my $n = -s "f";
        say "size $n";
    }
    return 1;
}
w();
''', tail='')
p('catch-called-sub', '''
sub measure() { my $n = -s "f"; say "size $n"; return 1; }
sub w() {
    try { die { fh => mk("f") }; } catch ($e) {
        $e = 1;
        measure();
    }
    return 1;
}
w();
''', tail='')
p('catch-string-die-local-dropped', '''
sub thrower() { my $fh = mk("f"); die "x\\n"; }
sub w() {
    try { thrower(); } catch ($e) {
        my $n = -s "f";
        say "size $n";
    }
    return 1;
}
w();
''', tail='')
p('catch-after-inner-try', '''
sub w() {
    try { die { fh => mk("f") }; } catch ($e) {
        $e = undef;
        try { die "second\\n"; } catch ($e2) { my $k = 1; }
        my $n = -s "f";
        say "size $n";
    }
    return 1;
}
w();
''', tail='')
p('catch-handle-itself', '''
sub w() {
    try { die mk("f"); } catch ($e) {
        $e = undef;
        my $n = -s "f";
        say "size $n";
    }
    return 1;
}
w();
''', tail='')
p('catch-returns-early', '''
sub w() {
    try { die { fh => mk("f") }; } catch ($e) {
        return 1;
    }
    return 2;
}
w();
''')
p('catch-loop-next', '''
for my $i (1 .. 2) {
    try { die { fh => mk("f") } if $i == 1; } catch ($e) {
        next;
    }
    my $n = -s "f";
    say "size $n";
}
''', tail='')
p('try-in-loop-second-pass', '''
my $n;
for my $i (1 .. 2) {
    if ($i == 2) { $n = -s "f"; }
    try { die { fh => mk("f") } if $i == 1; } catch ($e) { my $k = 1; }
}
say "size $n";
''', tail='')
# --- objects ---
def cls(name, classes, body, tail=T): p(name, classes.lstrip('\n') + body.lstrip('\n'), tail)
W = '''
sub w() {
    my $o = Node->new(fh => mk("f"));
    $o->go();
    return 1;
}
w();
'''
cls('obj-closure-field-only', '''
class Node {
    field $fh :param;
    field $cb;
    method go() { $cb = sub () { return $fh; }; return 1; }
}
''', W)
cls('obj-closure-self', '''
class Node {
    field $fh :param;
    field $cb;
    method go() { $cb = sub () { return $self; }; return 1; }
}
''', W)
cls('obj-closure-nothing', '''
class Node {
    field $fh :param;
    field $cb;
    method go() { $cb = sub () { return 1; }; return 1; }
}
''', W)
cls('obj-closure-other-field', '''
class Node {
    field $fh :param;
    field $k = 3;
    field $cb;
    method go() { $cb = sub () { return $k; }; return 1; }
}
''', W)
cls('obj-closure-calls-method', '''
class Node {
    field $fh :param;
    field $cb;
    method one() { return 1; }
    method go() { $cb = sub () { return $self->one(); }; return 1; }
}
''', W)
cls('obj-getter-outlives', '''
class Node {
    field $fh :param;
    field $k = 3;
    method go() { return sub () { return $k; }; }
}
''', '''
sub w() {
    my $o = Node->new(fh => mk("f"));
    my $c = $o->go();
    $o = undef;
    my $n = -s "f";
    say "size $n";
    return $c->();
}
w();
''', tail='')
cls('obj-getter-outlives-fh', '''
class Node {
    field $fh :param;
    field $k = 3;
    method go() { return sub () { return $fh; }; }
}
''', '''
sub w() {
    my $o = Node->new(fh => mk("f"));
    my $c = $o->go();
    $o = undef;
    my $n = -s "f";
    say "size $n";
    return 1;
}
w();
''', tail='')
cls('obj-adjust-self', '''
class Node {
    field $fh :param;
    field $me;
    ADJUST { $me = $self; }
    method go() { return 1; }
}
''', W)
cls('obj-array-field-self', '''
class Node {
    field $fh :param;
    field @kids;
    method go() { push(@kids, $self); return 1; }
}
''', W)
cls('obj-hash-field-self', '''
class Node {
    field $fh :param;
    field %h;
    method go() { $h{me} = $self; return 1; }
}
''', W)
cls('obj-array-field-closure', '''
class Node {
    field $fh :param;
    field @kids;
    field $cb;
    method go() { $cb = sub () { return scalar(@kids); }; return 1; }
}
''', W)
cls('obj-array-field-closure-in-it', '''
class Node {
    field $fh :param;
    field @kids;
    method go() { push(@kids, sub () { return scalar(@kids); }); return 1; }
}
''', W)
cls('obj-field-closure-in-other', '''
class Node {
    field $fh :param;
    field $cb;
    field $k;
    method go() { $k = sub () { return $cb; }; $cb = sub () { return $k; }; return 1; }
}
''', W)
cls('obj-default-closure', '''
class Node {
    field $fh :param;
    field $cb = sub () { return $fh; };
    method go() { return 1; }
}
''', W)
cls('obj-default-closure-self', '''
class Node {
    field $fh :param;
    field $cb = sub () { return $self; };
    method go() { return 1; }
}
''', W)
cls('obj-adjust-closure', '''
class Node {
    field $fh :param;
    field $cb;
    ADJUST { $cb = sub () { return $fh; }; }
    method go() { return 1; }
}
''', W)
cls('obj-my-method', '''
class Node {
    field $fh :param;
    field $me;
    my method tie() { $me = $self; return 1; }
    method go() { return $self->&tie(); }
}
''', W)
cls('obj-inherit', '''
class Base {
    field $fh :param;
    field $me;
    method tie() { $me = $self; return 1; }
}
class Node :isa(Base) {
    field $k = 1;
    method go() { return $self->tie(); }
}
''', W)
cls('obj-inherit-child-holds', '''
class Base {
    field $fh :param;
}
class Node :isa(Base) {
    field $me;
    method go() { $me = $self; return 1; }
}
''', W)
cls('obj-temp-receiver', '''
class Node {
    field $fh :param;
    method go() { return 1; }
}
''', '''
Node->new(fh => mk("f"))->go();
''')
cls('obj-temp-receiver-cycle', '''
class Node {
    field $fh :param;
    field $me;
    method go() { $me = $self; return 1; }
}
''', '''
Node->new(fh => mk("f"))->go();
''')
cls('obj-new-dies-default', '''
sub boom() { die "no\\n"; }
class Node {
    field $fh = mk("f");
    field $x = boom();
}
''', '''
try { my $o = Node->new(); } catch ($e) { my $k = 1; }
''')
cls('obj-new-dies-adjust-cycle', '''
class Node {
    field $fh = mk("f");
    field $me;
    ADJUST { $me = $self; die "no\\n"; }
}
''', '''
try { my $o = Node->new(); } catch ($e) { my $k = 1; }
''')
cls('obj-new-dies-adjust', '''
class Node {
    field $fh = mk("f");
    ADJUST { die "no\\n"; }
}
''', '''
try { my $o = Node->new(); } catch ($e) { my $k = 1; }
''')
cls('obj-new-unknown-param', '''
class Node {
    field $k :param = 1;
}
''', '''
try { my $o = Node->new(zzz => mk("f")); } catch ($e) { my $k = 1; }
''')
cls('obj-reader-copy', '''
class Node {
    field $fh :param :reader;
    field @kids :reader;
    method go() { push(@kids, $self); return 1; }
}
''', '''
sub w() {
    my $o = Node->new(fh => mk("f"));
    $o->go();
    my @k = $o->kids();
    return scalar(@k);
}
w();
''')
cls('obj-class-method', '''
class Node {
    field $fh :param;
    field $me;
    sub make($class, $n) { my $o = $class->new(fh => mk($n)); $o->go(); return 1; }
    method go() { $me = $self; return 1; }
}
''', '''
Node->make("f");
''')
cls('obj-two-objects', '''
class Node {
    field $fh :param = undef;
    field $other :param = undef;
    method link($o) { $other = $o; return 1; }
}
''', '''
sub w() {
    my $x = Node->new(fh => mk("f"));
    my $y = Node->new(other => $x);
    $x->link($y);
    return 1;
}
w();
''')
cls('obj-points-at-cycle', '''
class Node {
    field $fh :param = undef;
    field $other :param = undef;
    method link($o) { $other = $o; return 1; }
}
''', '''
sub w() {
    my $x = Node->new();
    $x->link($x);
    my $y = Node->new(fh => mk("f"), other => $x);
    return 1;
}
w();
''')
cls('role-self', '''
role Tied {
    field $me;
    method go() { $me = $self; return 1; }
}
class Node :does(Tied) {
    field $fh :param;
}
''', W)
cls('role-closure-field', '''
role Tied {
    field $cb;
    field $k = 2;
    method go() { $cb = sub () { return $k; }; return 1; }
}
class Node :does(Tied) {
    field $fh :param;
}
''', W)
# --- what a statement keeps ---
p('stmt-and', '''
sub ig($x) { return 1; }
sub size() { my $n = -s "f"; return $n; }
my $r = ig(mk("f")) && size();
say "size $r";
''', tail='')
p('stmt-if-cond', '''
sub ig($x) { return 1; }
if (ig(mk("f"))) {
    my $n = -s "f";
    say "size $n";
}
''', tail='')
p('stmt-while-cond', '''
sub ig($x) { return 1; }
my $once = 0;
while (ig(mk("f")) && !$once) {
    $once = 1;
    my $n = -s "f";
    say "size $n";
    last;
}
''', tail='')
p('stmt-for-list', '''
sub ig($x) { return 1; }
for my $i (ig(mk("f"))) {
    my $n = -s "f";
    say "size $n";
}
''', tail='')
p('stmt-for-list-elem', '''
for my $x (1, { fh => mk("f") }, 3) {
    next if ref($x);
    next if $x == 1;
    my $n = -s "f";
    say "size $n";
}
''', tail='')
p('stmt-ternary', '''
sub ig($x) { return 1; }
my $n = ig(mk("f")) ? -s "f" : 9;
say "size $n";
''', tail='')
p('stmt-call-args', '''
sub ig($x) { return 1; }
sub size() { my $n = -s "f"; return $n; }
sub second($x, $y) { return $y; }
my $n = second(ig(mk("f")), size());
say "size $n";
''', tail='')
p('stmt-interp', '''
sub ig($x) { return 1; }
sub size() { my $n = -s "f"; return $n; }
my $s = ig(mk("f")) . " size " . size();
say $s;
''', tail='')
p('stmt-return-expr', '''
sub ig($x) { return 1; }
sub size() { my $n = -s "f"; return $n; }
sub w() { return ig(mk("f")) + size(); }
my $r = w();
say "sum $r";
''', tail='')
p('stmt-void-call-then', '''
sub ig($x) { return 1; }
ig(mk("f"));
''')
p('stmt-anon-dropped', '''
my $k = { fh => mk("f") }->{none};
''')
p('stmt-anon-array-index', '''
my $k = [mk("f"), 2]->[1];
''')
p('stmt-list-assign-extra', '''
my ($x) = (1, mk("f"));
''')
p('stmt-hash-odd-overwrite', '''
my %h = (k => mk("f"), k => 2);
''')
p('stmt-do-block', '''
my $v = do { my $fh = mk("f"); 3; };
''')
p('arg-stack-cleared', '''
my $h = { fh => mk("f") };
sub f($x) {
    $h = undef;
    $x = undef;
    my $n = -s "f";
    say "size $n";
    return 1;
}
f($h);
''', tail='')
p('arg-stack-temp', '''
sub f($x) {
    $x = undef;
    my $n = -s "f";
    say "size $n";
    return 1;
}
f({ fh => mk("f") });
''', tail='')
p('arg-stack-handle', '''
sub f($x) {
    $x = undef;
    my $n = -s "f";
    say "size $n";
    return 1;
}
f(mk("f"));
''', tail='')
p('arg-closure-call', '''
my $f = sub ($x) {
    $x = undef;
    my $n = -s "f";
    say "size $n";
    return 1;
};
$f->(mk("f"));
''', tail='')
p('return-value-ignored-in-expr', '''
sub two() { return (mk("f"), 2); }
my $k = (two())[1];
''')
p('return-list-scalar', '''
sub two() { return (mk("f"), 2); }
my ($p, $q) = two();
$p = undef;
''')
IG = '''
sub ig($x) { return 1; }
sub size() { my $n = -s "f"; return $n; }
'''
def st(name, body): p(name, IG + body.lstrip('\n'), tail='')
st('cond-unless', '''
unless (!ig(mk("f"))) { say "size " . size(); }
''')
st('cond-elsif', '''
my $zero = 0;
if ($zero) { say "no"; } elsif (ig(mk("f"))) { say "size " . size(); }
''')
st('cond-else', '''
if (!ig(mk("f"))) { say "no"; } else { say "size " . size(); }
''')
st('cond-postfix-if', '''
say("size " . size()) if ig(mk("f"));
''')
st('cond-defined', '''
if (defined(mk("f"))) { say "size " . size(); }
''')
st('cond-ref-anon', '''
if (ref({ fh => mk("f") }) eq "HASH") { say "size " . size(); }
''')
st('cond-cstyle-for-init', '''
for (my $i = ig(mk("f")); $i < 2; $i++) { say "size " . size(); }
''')
st('cond-cstyle-for-test', '''
for (my $i = 0; $i < ig(mk("f")); $i++) { say "size " . size(); }
''')
st('cond-range', '''
for my $i (1 .. ig(mk("f"))) { say "size " . size(); }
''')
st('cond-map-list', '''
my @r = map { size() } (ig(mk("f")));
say "size $r[0]";
''')
st('cond-grep-list', '''
my @r = grep { say("size " . size()); 1 } (ig(mk("f")));
''')
st('cond-if-in-sub', '''
sub w() {
    if (ig(mk("f"))) { return size(); }
    return 9;
}
my $r = w();
say "size $r";
''')
st('cond-after-if', '''
if (ig(mk("f"))) { my $k = 1; }
say "size " . size();
''')
st('cond-scalar-assign-in-cond', '''
if ((my $r = ig(mk("f"))) == 1) { say "size " . size(); }
''')
st('cond-nested-if', '''
my $one = 1;
if ($one) { if (ig(mk("f"))) { say "size " . size(); } }
''')
st('cond-while-postfix', '''
my $go = 1;
while ($go && ig(mk("f"))) { $go = 0; say "size " . size(); }
''')
cls('cond-method-on-temp', '''
class Writer {
    field $fh :param;
    method put($s) { print $fh $s; return 1; }
}
''', '''
if (Writer->new(fh => mk("f"))->put(" there")) {
    my $n = -s "f";
    say "size $n";
}
''', tail='')
cls('cond-method-on-temp-read', '''
class Writer {
    field $fh :param;
    method put($s) { print $fh $s; return 1; }
}
''', '''
if (Writer->new(fh => mk("f"))->put(" there")) {
    open(my $in, "<", "f") or die "no\\n";
    my $l = <$in>;
    say defined($l) ? "read [$l]" : "read nothing";
}
''', tail='')
# --- a scope left: does a slot keep what perl freed ---
p('scope-last', '''
for my $i (1 .. 1) { my $fh = mk("f"); last; }
''')
p('scope-while-last', '''
my $one = 1;
while ($one) { my $fh = mk("f"); last if $one; }
''')
p('scope-next-iteration', '''
for my $i (1 .. 2) {
    if ($i == 2) { my $n = -s "f"; say "size $n"; }
    my $fh;
    if ($i == 1) { $fh = mk("f"); }
}
''', tail='')
p('scope-try-local-same-frame', '''
try { my $fh = mk("f"); die "x\\n"; } catch ($e) {
    my $n = -s "f";
    say "size $n";
}
''', tail='')
p('scope-try-cycle-same-frame', '''
try { my $h = { fh => mk("f") }; $h->{self} = $h; die "x\\n"; } catch ($e) {
    my $n = -s "f";
    say "size $n";
}
''', tail='')
p('scope-if-my-in-cond', '''
if ((my $fh = mk("f"))) { my $k = 1; }
''')
p('scope-return-from-nested', '''
sub w() {
    for my $i (1 .. 3) {
        my $h = { fh => mk("f") };
        if ($i == 1) { return 1; }
    }
    return 2;
}
w();
''')
p('scope-deep-recursion', '''
sub r($d, $fh) {
    if ($d == 0) { return 1; }
    return r($d - 1, $fh);
}
r(20, mk("f"));
''')
p('scope-closure-called-local', '''
my $f = sub () { my $fh = mk("f"); return 1; };
$f->();
''')
p('scope-foreach-var', '''
for my $h ({ fh => mk("f") }) { my $k = 1; }
''')
p('scope-foreach-array-cleared', '''
my @l = ({ fh => mk("f") });
for my $h (@l) { my $k = 1; }
@l = ();
''')
p('scope-catch-var-after', '''
try { die mk("f"); } catch ($e) { my $k = 1; }
''')
p('scope-swap', '''
my $x = mk("f");
my $y = 1;
($x, $y) = ($y, $x);
$y = undef;
''')
p('scope-string-of-handle', '''
my $x = mk("f");
my $s = "$x";
$x = undef;
''')
p('scope-refaddr', '''
my $x = { fh => mk("f") };
my $k = refaddr($x);
$x = undef;
''')
p('scope-hash-key', '''
my %h;
my $x = { fh => mk("f") };
$h{$x} = 1;
$x = undef;
''')
p('scope-array-copy', '''
my @one = ({ fh => mk("f") });
my @two = @one;
@one = ();
$two[0] = undef;
''')
p('scope-shift-void', '''
my @l = (mk("f"), 1);
shift(@l);
''')
p('scope-delete-void', '''
my %h = (fh => mk("f"));
delete $h{fh};
''')
p('scope-undef-array', '''
my @l = (mk("f"));
@l = ();
''')
p('scope-array-shrink', '''
my @l = (1, mk("f"));
$#l = 0;
''')
p('scope-hash-reassign', '''
my %h = (fh => mk("f"));
%h = ();
''')
p('scope-aref-overwrite', '''
my $r = [mk("f")];
$r->[0] = 1;
''')
p('scope-nested-data', '''
my $d = { list => [1, { deep => [mk("f")] }] };
$d->{list}[1]{deep} = [];
''')
p('scope-join-map', '''
my $s = join(",", map { ref($_) } (mk("f"), [1]));
''')
p('scope-sort-cycles', '''
sub w() {
    my @l = map { my $h = { k => $_, fh => $_ == 2 ? mk("f") : undef }; $h->{self} = $h; $h } (3, 2, 1);
    my @s = sort { $a->{k} <=> $b->{k} } @l;
    return scalar(@s);
}
w();
''')
# --- other things a program can see of a held handle ---
C = '''
sub w() {
    my $h = { fh => mk("f") };
    $h->{self} = $h;
    return 1;
}
w();
'''
p('seen-unlink-reopen', C + '''
unlink("f");
open(my $g, ">", "f") or die "no\\n";
print $g "AB";
close($g);
my $n = -s "f";
say "size $n";
''', tail='')
p('seen-rename-size', C + '''
rename("f", "g") or die "no\\n";
my $n = -s "g";
say "size $n";
''', tail='')
p('seen-rename-exists', C + '''
rename("f", "g") or die "no\\n";
say -e "f" ? "f yes" : "f no";
say -e "g" ? "g yes" : "g no";
''', tail='')
p('seen-e-and-f', C + '''
say -e "f" ? "yes" : "no";
say -f "f" ? "file" : "not";
''', tail='')
p('seen-append', C + '''
open(my $g, ">>", "f") or die "no\\n";
print $g "AB";
close($g);
''', tail='')
p('seen-read-open', C + '''
open(my $g, "<", "f") or die "no\\n";
my $l = <$g>;
say defined($l) ? "read [$l]" : "read nothing";
''', tail='')
p('seen-z', C + '''
say -z "f" ? "empty" : "not empty";
''', tail='')
p('seen-readdir', C + '''
opendir(my $d, ".") or die "no\\n";
my @n = sort(grep { $_ ne "." && $_ ne ".." && $_ ne "t" } readdir($d));
say "@n";
''', tail='')
p('seen-two-held-same-order', '''
sub w($n, $text) {
    open(my $fh, ">>", $n) or die "no\\n";
    print $fh $text;
    my $h = { fh => $fh };
    $h->{self} = $h;
    return 1;
}
w("f", "one");
w("g", "two");
say "done";
''', tail='')
p('seen-die-no-newline-held-read', '''
sub w() {
    open(my $o, ">", "f") or die "no\\n";
    print $o "a\\nb\\n";
    close($o);
    open(my $fh, "<", "f") or die "no\\n";
    my $l = <$fh>;
    my $h = { fh => $fh };
    $h->{self} = $h;
    return 1;
}
w();
die "stop";
''', tail='')
p('seen-die-no-newline-freed-read', '''
sub w() {
    open(my $o, ">", "f") or die "no\\n";
    print $o "a\\nb\\n";
    close($o);
    open(my $fh, "<", "f") or die "no\\n";
    my $l = <$fh>;
    return 1;
}
w();
die "stop";
''', tail='')
# --- a my in a condition: perl keeps it to the end of the block around the statement ---
p('condmy-open-idiom', '''
use v5.42;
if (open(my $fh, ">", "f")) {
    print $fh "hello";
}
my $n = -s "f";
say "size $n";
''', tail='', head='')
p('condmy-open-idiom-read', '''
use v5.42;
if (open(my $fh, ">", "f")) {
    print $fh "hello\\n";
}
open(my $in, "<", "f") or die "no\\n";
my $l = <$in>;
say defined($l) ? "read [$l]" : "read nothing";
''', tail='', head='')
p('condmy-open-idiom-in-sub', '''
use v5.42;
sub put($name) {
    if (open(my $fh, ">", $name)) {
        print $fh "hello";
    }
    my $n = -s $name;
    return $n;
}
say "size " . put("f");
''', tail='', head='')
p('condmy-open-idiom-after-sub', '''
use v5.42;
sub put($name) {
    if (open(my $fh, ">", $name)) {
        print $fh "hello";
    }
    return 1;
}
put("f");
my $n = -s "f";
say "size $n";
''', tail='', head='')
p('condmy-unless-open', '''
use v5.42;
unless (open(my $fh, ">", "f")) { die "no\\n"; }
my $n = -s "f";
say "size $n";
''', tail='', head='')
p('condmy-while', '''
my @q = (mk("f"));
while (defined(my $x = shift(@q))) { my $k = 1; }
''')
p('condmy-for-cstyle', '''
for (my $x = mk("f"); defined($x); $x = undef) { my $k = 1; }
''')
p('condmy-for-cstyle-kept', '''
my $go = 1;
for (my $x = mk("f"); $go; $go = 0) { my $k = 1; }
''')
p('condmy-elsif', '''
my $zero = 0;
if ($zero) { my $k = 1; } elsif ((my $fh = mk("f"))) { my $k = 2; }
''')
p('condmy-postfix', '''
my $k = 1 if (my $fh = mk("f"));
''')
p('condmy-in-loop-body', '''
for my $i (1 .. 2) {
    if ($i == 2) { my $n = -s "f"; say "size $n"; }
    if ($i == 1 && (my $fh = mk("f"))) { my $k = 1; }
}
''', tail='')
p('condmy-in-bare-block', '''
{
    if ((my $fh = mk("f"))) { my $k = 1; }
}
''')
# --- for the sanitizers: many handles, some held and some not, and collections between ---
p('san-mixed', '''
open(my $src, ">", "src") or die "no\\n";
close($src);
my $made = 0;
for my $i (1 .. 60) {
    my $h = { n => $i };
    if (open(my $fh, "<", "src")) { $h->{fh} = $fh; $made++; }
    if ($i % 3 == 0) { $h->{self} = $h; }
    if ($i % 3 == 1) { my $c; $c = sub () { my $k = $c; return $h; }; }
    if ($i % 5 == 0) { my $pad = "x" x 300000; }
}
sub w() {
    my $h = { fh => mk("f") };
    my $o = { h => $h, list => [$h, $h, $h] };
    $h->{o} = $o;
    return 1;
}
w();
say "made $made";
''')
