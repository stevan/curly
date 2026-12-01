# kind: refused
# the roles perl dies (17b-names): Cannot reopen existing role "R".
use v5.42;
use experimental 'class';
role R { }
role R { }
