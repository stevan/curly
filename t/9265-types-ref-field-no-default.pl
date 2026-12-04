# kind: refused
# A field with no default and no :param is undef.
use v5.42;
use experimental "class";
class C {
    field Int $n;
}
