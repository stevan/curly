# Stevan's sketch of 2026-12-01, in the language (step 17c; D339, D340):
# a class wrapping a scalar, an array, a hash and a sub, and a subclass of
# the hash's whose ADJUST checks it. Refereed by tools/repr-referee (D338).
use v5.42;
use experimental 'class';

class ErrorMessage :repr(SCALAR) {
    method to_string () { return 'ERROR: ' . $$self }
}

class Stack :repr(ARRAY) {
    method push (@items) { push @$self => @items; return }
    method pop () { return pop @$self }
    method peek () { return $self->[-1] }
    method size () { return scalar @$self }
}

class Record :repr(HASH) {
    method has ($key) { return exists $self->{$key} }
    method get ($key) { return $self->{$key} }
    method set ($key, $value) { $self->{$key} = $value; return }
    method keys () { return sort keys %$self }
    method to_string () {
        my $out = '';
        foreach my $key (sort keys %$self) { $out .= $key . " : " . $self->{$key} . "\n" }
        return $out;
    }
}

class UserRecord :isa(Record) {
    ADJUST {
        die "Incomplete user\n"
            unless $self->has('first_name') && $self->has('last_name');
    }
    method first_name () { $self->get('first_name') }
    method last_name () { $self->get('last_name') }
}

class Supplier :repr(CODE) {
    method get () { return $self->() }
}

my $has_error = 1;
try { die ErrorMessage->new("Got an error!") if $has_error } catch ($e) { say $e->to_string }

my @items = (1, 2);
my $stack = Stack->new(@items);
$stack->push(3, 4);
say $stack->pop, $stack->peek, $stack->size, " @items";

my %user = (first_name => 'Ada', last_name => 'Lovelace');
my $user = UserRecord->new(map { ($_ => $user{$_}) } sort keys %user);
$user->set(age => 36);
print $user->to_string;
say join ",", $user->keys;
say $user->first_name, " ", $user->last_name;
say exists $user{age} ? "shared" : "copied";
try { UserRecord->new(first_name => 'X') } catch ($e) { print "caught $e" }

my $n = 0;
my $f = sub { ++$n };
my $supplier = Supplier->new($f);
say $supplier->get, $supplier->get, " ", ref $f, " ", ref $supplier;
say reftype($_) for $stack, $user, $supplier;
say ref($stack), " ", blessed($user), " ", ($user isa Record ? "isa Record" : "not");
