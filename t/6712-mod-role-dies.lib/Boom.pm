use v5.42;
use experimental 'class';
role Boom {
    method boom {
        die "boom";
    }
}
