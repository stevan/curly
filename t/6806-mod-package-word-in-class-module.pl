# inc: t/6806-mod-package-word-in-class-module.lib
# T879: in a class, a role or a package block of a module with no package line, __PACKAGE__ is theirs, whatever package uses the module.
use v5.42;
use experimental 'class';
package App;
use Bare;
say Bare->new->where;
say Bare::Fn::where();
say __PACKAGE__;
