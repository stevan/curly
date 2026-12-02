cd "$(dirname "$0")"
for i in "-I lib" "-Ilib/" "-I./lib" "-Ilib//" "-I lib/." "-I sub/../lib" "-I$PWD/lib" "-I nothere -I lib" "-I lib -I ./lib"; do echo "== $i"; $CURLY_PERL $i main.pl 2>&1; done
echo "== ./main.pl"; $CURLY_PERL -Ilib ./main.pl 2>&1
echo "== from sub"; (cd sub && $CURLY_PERL -I../lib ../main.pl 2>&1)
echo "== PERL5LIB"; PERL5LIB=lib $CURLY_PERL main.pl 2>&1
