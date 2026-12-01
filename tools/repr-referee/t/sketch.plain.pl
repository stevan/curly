use v5.42;

package ErrorMessage {
    sub new ($class, $v) { bless \$v, $class }
    sub to_string ($self) { return 'ERROR: ' . $$self }
}

package Stack {
    sub new ($class, @v) { bless [@v], $class }
    sub push ($self, @items) { push @$self => @items; return }
    sub pop ($self) { return pop @$self }
    sub peek ($self) { return $self->[-1] }
    sub size ($self) { return scalar @$self }
}

package Record {
    sub new ($class, %v) { my $self = bless {%v}, $class; $self->_adjust; $self }
    sub _adjust ($self) { }
    sub has ($self, $key) { return exists $self->{$key} }
    sub get ($self, $key) { return $self->{$key} }
    sub set ($self, $key, $value) { $self->{$key} = $value; return }
    sub to_string ($self) {
        my $out = '';
        foreach my $key (sort keys %$self) { $out .= $key . " : " . $self->{$key} . "\n" }
        return $out;
    }    # after its callers: a `sub keys` before them warns, and a `method keys` does not
    sub keys ($self) { return sort keys %$self }
}

package UserRecord {
    our @ISA = ('Record');
    sub _adjust ($self) {
        die "Incomplete user\n"
            unless $self->has('first_name') && $self->has('last_name');
    }
    sub first_name ($self) { $self->get('first_name') }
    sub last_name ($self) { $self->get('last_name') }
}

package Supplier {
    sub new ($class, $f) { bless sub { goto &$f }, $class }
    sub get ($self) { return $self->() }
}

my $msg = "Got an error!";
try { die ErrorMessage->new($msg) } catch ($e) { say $e->to_string }

my @items = (1, 2);
my $stack = Stack->new(@items);
$stack->push(3, 4);
say $stack->pop, $stack->peek, $stack->size, " @items";

my %user = (first_name => 'Ada', last_name => 'Lovelace');
my $user = UserRecord->new(%user);
$user->set(age => 36);
print $user->to_string;
say join ",", $user->keys;
say exists $user{age} ? "shared" : "copied";
try { UserRecord->new(first_name => 'X') } catch ($e) { print "caught $e" }

my $n = 0;
my $f = sub { ++$n };
my $supplier = Supplier->new($f);
say $supplier->get, $supplier->get, ref $f, ref $supplier;
say builtin::reftype($_) for $stack, $user, $supplier;
say ref(\@$stack), ref(\%$user);
