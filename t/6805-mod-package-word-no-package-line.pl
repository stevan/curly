# kind: refused
# inc: t/6805-mod-package-word-no-package-line.lib
# perl compiles the module in the package of the use that loads it: App (T879).
use v5.42;
package App;
use Bare;
