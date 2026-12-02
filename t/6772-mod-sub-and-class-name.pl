# kind: refused
# perl calls the sub, and takes what it gives for the class (T861).
use v5.42;
use experimental 'class';
package Geo {
    sub Point() {
        return "Other";
    }
}
class Geo::Point { }
class Other { }
