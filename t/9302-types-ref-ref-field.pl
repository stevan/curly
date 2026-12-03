# kind: refused
# A field is written through as a my is (T954).
use v5.42;
use experimental "class";
class Box {
    field Int $n :param;
    method r { return \$n; }
}
