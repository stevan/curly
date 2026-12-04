# A file whose one annotation is on a requirement is erased for perl like any other (D388, D371).
use v5.42;
use experimental "class";
role Named {
    method name returns Str;
    method greet { return "hi from " . $self->name; }
}
class Rock {
    method name { return "rock"; }
}
say Rock->new->name;
