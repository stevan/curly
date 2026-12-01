use v5.42;

package Base {
    sub new ($class, @v) { bless [@v], $class }
    sub hook ($self) { }
    my sub quiet ($self) { }
    sub run ($self) {
        my @got = $self->hook;
        my @also = quiet($self);
        return scalar(@got) . " " . scalar(@also);
    }
}

my $base = Base->new;
say $base->run;
my $one = $base->hook;
say defined $one ? "defined: $one" : "undef";
