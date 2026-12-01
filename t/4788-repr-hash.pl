# A HASH representation (step 17c; D339, D340): `new` copies its pairs; a
# subclass's ADJUSTs run after its parent's, root first, each seeing the
# instance made; `__CLASS__->new` makes the instance's own class.
use v5.42;
use experimental 'class';

my @log;

class Config :repr(HASH) {
    ADJUST { push @log, "Config sees " . join(",", sort keys %$self) }
    method get ($k) { return $self->{$k} // "none" }
    method set ($k, $v) { $self->{$k} = $v; return $self }
    method drop ($k) { return delete $self->{$k} }
    method names () { return join ",", sort keys %$self }
    method count () { return scalar keys %$self }
    method with ($k, $v) { return __CLASS__->new((map { ($_ => $self->{$_}) } sort keys %$self), $k => $v) }
}

class Strict :isa(Config) {
    ADJUST { push @log, "Strict for " . __CLASS__; $self->{strict} = 1 }
    ADJUST { return; push @log, "never" }
    ADJUST { push @log, "Strict again" }
}

my %given = (a => 1, b => 2);
my $c = Config->new(map { ($_ => $given{$_}) } sort keys %given);
$c->set(c => 3);
say $c->names, " ", $c->get("a"), " ", $c->get("z"), " | ", join(",", sort keys %given);
say $c->drop("a"), " ", $c->count, " ", exists $c->{a} ? "there" : "gone";

my $s = Strict->new(x => 9);
say $s->names, " ", ref $s;
my $t = $s->with(y => 10);
say $t->names, " ", ref $t, " ", $s->names;
say $_ for @log;
say join ",", map { "$_=$c->{$_}" } sort keys %$c;
