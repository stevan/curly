# inc: t/6923-mod-import-in-package.lib
# D350: an import is seen in a package block of the file, where a bare name is otherwise the block's package's.
use v5.42;
use Test qw(ok);
package Q {
    sub g () {
        return ok(1, "from Q::g");
    }
}
Q::g();
ok(1, "and after the block");
