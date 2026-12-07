# kind: refused
# perl does not compile it under use v5.42: Bareword filehandle "DIR" not allowed.
use v5.42;
opendir(DIR, ".");
