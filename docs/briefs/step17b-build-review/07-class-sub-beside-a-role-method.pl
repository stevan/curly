use v5.42;
use experimental 'class';
role R { method mm { "role mm" } }
class C :does(R) { sub mm ($class) { "class sub mm" } }
say C->new->mm;
say C->mm;
