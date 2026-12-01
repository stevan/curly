use v5.42;
use experimental 'class';

# A method's and an ADJUST's closures over the file's lexicals; `my method`
# and `->&`; `__CLASS__`; `new` on an instance; a plain class beside.
my $made = 0;
my @log;

class Counter :repr(SCALAR) {
    ADJUST { $made++; push @log, "adjust " . __CLASS__ }
    my method bump ($by) { $$self += $by; return $self }
    method inc () { $self->&bump(1); return $$self }
    method twice () { $self->&bump(2)->&bump(3); return $$self }
    method again () { return __CLASS__->new(100) }
    method class () { return __CLASS__ }
}

class Sub :isa(Counter) {
    ADJUST { return; push @log, "never" }
    ADJUST { push @log, "sub " . $$self }
}

class Plain {
    field $c :param;
    method show () { return "plain " . $c->inc }
}

my $c = Counter->new(5);
say $c->inc, " ", $c->inc;
my $s = Sub->new(10);
say $s->inc, " ", $s->class, " ", ref $s->again, " ", $s->again->inc;
say Plain->new(c => $c)->show;
say $made;
say for @log;
