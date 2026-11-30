# kind: refused
# perl warns "Ambiguous call resolved as CORE::length()" where the class uses length (D323, review W3).
use v5.42;
use experimental 'class';
class P { sub length ($class) { return 1 } method n { return length('ab') } }
