use v5.42;
use experimental 'class';
class Bare {
    method where {
        return __PACKAGE__;
    }
}
package Bare::Fn {
    sub where() {
        return __PACKAGE__;
    }
}
