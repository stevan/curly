use v5.42;
package Shape;
sub area($w, $h) {
    return Shape::Util::double($w * $h) / 2;
}
package Shape::Util {
    sub double($n) {
        return $n * 2;
    }
}
