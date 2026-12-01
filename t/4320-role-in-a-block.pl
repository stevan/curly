# kind: refused
# the roles perl runs it: a role may be declared in a block.
use v5.42;
use experimental 'class';
{
    role R { }
}
