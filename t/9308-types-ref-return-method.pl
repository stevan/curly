# kind: refused
# A method's return is held as a sub's.
use v5.42;
use experimental "class";
class C {
    method m returns Str {
        return [1];
    }
}
