use v5.42;
package Shape25;
use experimental "class";
sub area(Num $w, Num $h) returns Num {
    return $w * $h;
}
sub label(Str $name) returns Str {
    my Str $made = "[" . $name . "]";
    return $made;
}
class Rect25 {
    field Num $w :param;
    field Num $h :param;
    method area returns Num { return $w * $h; }
}
