use v5.42;
use experimental "class";
# refuse: the representations are SCALAR, ARRAY, HASH and CODE
class A :repr(STR) { }
