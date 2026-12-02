use v5.42;
use experimental 'class';
use Animal;
class Dog :isa(Animal) {
    method speak {
        return $self->name . " barks (" . $self->id . ")";
    }
}
