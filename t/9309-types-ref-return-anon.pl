# kind: refused
# A sub with no name is held as a named one.
use v5.42;
my $f = sub () returns Bool {
    return 0;
};
