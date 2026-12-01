# kind: refused
# the roles perl warns (T803-twice): Method m redefined, and takes the second.
use v5.42;
use experimental 'class';
role R {
    method m { 1 }
    method m { 2 }
}
