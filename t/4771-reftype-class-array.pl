# kind: refused
# perl prints ARRAY (T838-ref): ref of the object is the class's name, which is a reftype's.
use v5.42;
use experimental 'class';
class ARRAY { }
say ref(ARRAY->new);
