use v5.42;
use experimental 'class';
my $made = 0;
package Animal::Count {
    sub made() {
        return $made;
    }
}
class Animal::Base {
    field $id = ++$made;
    method id {
        return $id;
    }
}
class Animal :isa(Animal::Base) {
    field $name :param :reader;
    method speak {
        return $name . " makes a sound (" . $self->id . ")";
    }
    sub kind($class) {
        return "animal " . $class;
    }
}
