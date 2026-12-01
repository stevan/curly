use v5.42;

my $made = 0;
my @log;

package Counter {
    sub new ($class, $v) {
        $class = ref $class if builtin::blessed $class;
        my $self = bless \$v, $class;
        $made++; push @log, "adjust " . ref $self;
        $self->_adjust;
        return $self;
    }
    sub _adjust ($self) { }
    my sub bump ($self, $by) { $$self += $by; return $self }
    sub inc ($self) { bump($self, 1); return $$self }
    sub twice ($self) { bump(bump($self, 2), 3); return $$self }
    sub again ($self) { return ref($self)->new(100) }
    sub class ($self) { return ref $self }
}

package Sub {
    our @ISA = ('Counter');
    sub _adjust ($self) { push @log, "sub " . $$self }
}

package Plain {
    sub new ($class, %a) { bless { c => $a{c} }, $class }
    sub show ($self) { return "plain " . $self->{c}->inc }
}

my $c = Counter->new(5);
say $c->inc, " ", $c->inc;
my $s = Sub->new(10);
say $s->inc, " ", $s->class, " ", ref $s->again, " ", $s->again->inc;
say Plain->new(c => $c)->show;
say $made;
say for @log;
