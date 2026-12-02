# inc: t/6723-mod-one.lib
# T871: a module's last 1; does nothing; a module of statements and classes has no package line.
use v5.42;
use experimental 'class';
use One;
use Plain;
say One::f();
say Plain::Thing->new->name;
