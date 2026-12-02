# kind: dies
# inc: t/6712-mod-role-dies.lib
# T864: a die in a role's method names the role's file.
use v5.42;
use experimental 'class';
use Boom;
class Thing :does(Boom) { }
say "before";
Thing->new->boom;
