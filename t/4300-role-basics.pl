# Roles (step 17b; D332, D333, D335): a role's fields, methods, readers,
# writers and parameters composed into each class that does it; a class's
# own method over a role's, and a role's over an inherited one (T808); a
# required method met by the class, a parent, a reader, a writer or another
# role (T808, T823); a role doing a role, and a role's method over its
# sub-role's (T820); `my method`s of two origins (17b-lexical); a closure
# over a role's field; __CLASS__ in a role; one role at two offsets (T819);
# a file variable and a field of one name, each where perl sees it (T822,
# the review's 13).
use v5.42;
use experimental 'class';
my $tag = "file";
role Counter {
    field $count :param = 0;
    field @seen;
    method bump($by = 1) {
        $count += $by;
        push @seen, $by;
        return $count;
    }
    method count { $count }
    method history { join(",", @seen) }
    method who { "Counter in " . __CLASS__ }
}
role Named {
    field $name :param :reader;
    field $note :writer = "none";
    method name_and_note { "$name/$note" }
}
class Clicker :does(Counter, Named) {
    field $label :param = "clicks";
    method label { $label }
    method who { "Clicker itself" }
}
my $c = Clicker->new(name => "c1", count => 10);
$c->bump;
$c->bump(5);
say $c->count, " ", $c->history, " ", $c->name, " ", $c->label, " ", $c->who;
say $c->set_note("hi")->name_and_note;
say(($c does Counter) ? "does Counter" : "no", " ", ($c does Named) ? "does Named" : "no", " ", ref $c);

# A role's method over an inherited one; a requirement a parent meets.
role Speaker {
    method speak { "role speaks" }
    method volume;
}
class Base {
    method speak { "base speaks" }
    method volume { 11 }
}
class Loud :isa(Base) :does(Speaker) { }
my $l = Loud->new;
say $l->speak, " ", $l->volume, " ", ($l isa Base) ? "isa Base" : "no", " ", ($l does Speaker) ? "does" : "no";

# Requirements met by a reader, a writer, and another role.
role NeedsX {
    method x;
    method set_y;
    method z;
    method sum { $self->x + $self->z }
}
role GivesZ {
    method z { 100 }
}
class Meets :does(NeedsX, GivesZ) {
    field $x :param :reader;
    field $y :writer = 0;
}
say Meets->new(x => 5)->sum;

# A role doing a role: the sub-role's methods, and the role's own over them.
role Base2 {
    method greet { "hello from Base2" }
    method part { "base part" }
}
role Over :does(Base2) {
    method part { "over part" }
}
class UsesOver :does(Over) { }
my $u = UsesOver->new;
say $u->greet, "; ", $u->part, "; ", ($u does Base2) ? "does Base2" : "no", " ", ($u does Over) ? "does Over" : "no";

# A my method in a role and one of the same name in the class: each its
# origin's.
role Secret {
    my method hidden { "role's" }
    method reveal { $self->&hidden }
}
class Keeper :does(Secret) {
    my method hidden { "class's" }
    method own { $self->&hidden }
}
my $k = Keeper->new;
say $k->reveal, " ", $k->own;

# A closure over a role's field, and __CLASS__->new in a role.
role Cloner {
    field $gen :param = 0;
    method generation { $gen }
    method again { __CLASS__->new(gen => $gen + 1) }
    method counter {
        return sub { $gen += 1; return $gen };
    }
}
class Sheep :does(Cloner) { }
class Lamb :isa(Sheep) { }
my $s = Lamb->new;
my $next = $s->counter;
$next->();
$next->();
say ref($s->again), " ", $s->again->generation, " ", $s->generation;

# One role at two offsets: after a parent's field, and before a field of
# the class's own.
role Slot {
    field $r = "r";
    method get { $r }
    method set($v) { $r = $v }
}
class P1 {
    field $p = "p";
    method p { $p }
}
class C1 :isa(P1) :does(Slot) { }
class D1 :does(Slot) {
    field $d = "d";
    method d { $d }
}
my $c1 = C1->new;
my $d1 = D1->new;
$c1->set("c");
$d1->set("o");
say $c1->get, $c1->p, $d1->get, $d1->d;

# A file variable and a field of one name: the role's code sees the role's
# field, the class's the file's; a my beside a field of another origin.
role Tagged {
    field $tag = "role";
    method role_tag { $tag }
}
class Tagger :does(Tagged) {
    method class_tag { $tag }
    method shadow {
        my $count = 6;
        return $count;
    }
}
my $t = Tagger->new;
say $t->role_tag, $t->class_tag, " ", $t->shadow;
