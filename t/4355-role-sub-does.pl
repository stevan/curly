# kind: refused
# the roles perl warns (T806-sub): Ambiguous call resolved as CORE::does().
use v5.42;
use experimental 'class';
sub does() {
    return 1;
}
