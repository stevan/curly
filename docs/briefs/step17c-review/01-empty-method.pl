use v5.42;
use experimental 'class';

# A stub method, with a signature and an empty body, as a base class
# leaves for a subclass to fill. perl's `class` and the language give
# the empty list (undef for one value); the referee gives 1.
class Base :repr(ARRAY) {
    method hook () { }
    my method quiet () { }
    method run () {
        my @got = $self->hook;
        my @also = $self->&quiet;
        return scalar(@got) . " " . scalar(@also);
    }
}

my $base = Base->new;
say $base->run;
my $one = $base->hook;
say defined $one ? "defined: $one" : "undef";
