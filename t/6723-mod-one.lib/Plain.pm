use v5.42;
use experimental 'class';
say "Plain";
class Plain::Thing {
    method name {
        return "thing";
    }
}

1;
