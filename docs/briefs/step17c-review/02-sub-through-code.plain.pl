use v5.42;

package Supplier {
    sub new ($class, $f) { bless sub { goto &$f }, $class }
    sub get ($self) { return $self->() }
}

my $f;
$f = sub { return ref(__SUB__) . " " . (__SUB__ == $f ? "f" : "not f") };
my $s = Supplier->new($f);
say $f->();
say $s->();
say $s->get;
