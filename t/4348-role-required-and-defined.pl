# kind: refused
# the roles perl runs it (T826): the definition meets the requirement.
use v5.42;
use experimental 'class';
role R {
    method m;
    method m { "def" }
}
