# inc: t/6710-mod-classes.lib
# Classes across files: a parent in another file, a class method, isa, a field's default that reads its file's my.
use v5.42;
use experimental 'class';
use Animal;
use Dog;
my $d = Dog->new(name => "Rex");
say $d->speak;
say $d isa Animal ? "isa Animal" : "not";
say Dog->kind;
say ref $d;
say Animal->new(name => "It")->speak;
say Animal::Count::made();
