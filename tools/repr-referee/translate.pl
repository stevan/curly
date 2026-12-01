#!/usr/bin/env perl
# The referee of representations (step 17c): a program with `class NAME
# :repr(R)` in it, turned into the plain Perl that means the same, for
# perl 5.42 to run. perl's `class` has no representations, and Perl has
# had them since 5.000, as a reference blessed into a package; this writes
# each class with a representation as that package, and leaves every other
# line of the program as it is.
#
#     perl tools/repr-referee/translate.pl FILE.pl > OUT.pl
#
# What a class with a representation means IS this translation (D338): its
# `new` copies the arguments into a fresh SCALAR, ARRAY or HASH, or wraps
# the one code reference in a new sub (CODE), blesses that, and runs every
# ADJUST from the root class down; a method is a sub whose first argument is
# the instance, checked as perl's `method` checks it.
#
# It shares no code with the compiler (D7). It reads the source with a
# scanner that knows strings, comments and quote-like operators well enough
# for the tests' programs, and it refuses, exit 2 and a message, whatever it
# cannot translate exactly: a heredoc, POD, a `field` or `:does` in such a
# class, a `method` of another shape. Line numbers are kept: every
# replacement is on the line of what it replaces, and a `#line` directive
# follows the support code, so perl's messages name the program's lines.
use v5.42;

my $path = shift // die "usage: translate.pl FILE.pl\n";
open my $fh, '<:raw', $path or refuse(0, "cannot read $path: $!");
my $src = do { local $/; <$fh> };
close $fh;

sub refuse ($pos, $msg) {
    my $line = $pos ? 1 + (() = substr($src, 0, $pos) =~ /\n/g) : 0;
    print STDERR "translate.pl: $path" . ($line ? ":$line" : '') . ": $msg\n";
    exit 2;
}

# ---- the scanner: $code is the source with every character that is not
# code (a string's, a comment's, a pattern's) made a blank, newlines kept,
# so that the searches below match code alone and positions agree.
my $code = $src;
{
    my $n = length $src;
    my $i = 0;
    my $last = '';    # the last significant code character, for `/`
    # Whether each open `{` is a subscript's or a dereference's (after a
    # variable, `->`, `]`, `}` or a sigil), whose `}` ends a value, so that
    # a `/` after it is division: `$self->{n} / 2` (step 17c's build
    # review, finding 1).
    my @braces;
    my $lastword = '';
    my $blank = sub ($from, $to) {    # [from, to)
        for my $k ($from .. $to - 1) {
            substr($code, $k, 1) = ' ' unless substr($src, $k, 1) eq "\n";
        }
    };
    my %close = ('(' => ')', '[' => ']', '{' => '}', '<' => '>');
    # One delimited part from $i (at the opening delimiter); its end, after
    # the closing one.
    my $part = sub ($at) {
        my $open = substr($src, $at, 1);
        my $shut = $close{$open} // $open;
        my $depth = 1;
        my $k = $at + 1;
        while ($k < $n) {
            my $c = substr($src, $k, 1);
            if ($c eq '\\') { $k += 2; next }
            if ($shut ne $open && $c eq $open) { $depth++ }
            elsif ($c eq $shut) { $depth--; return $k + 1 if $depth == 0 }
            $k++;
        }
        refuse($at, "an unterminated quote-like operator");
    };
    while ($i < $n) {
        my $c = substr($src, $i, 1);
        my $rest = substr($src, $i, 40);
        if ($i == 0 || substr($src, $i - 1, 1) eq "\n") {
            refuse($i, "POD is not translated") if $rest =~ /^=[a-z]/;
            if ($rest =~ /^__(?:END|DATA)__\b/) { $blank->($i, $n); last }
        }
        if ($c eq '#') {
            my $e = index($src, "\n", $i);
            $e = $n if $e < 0;
            $blank->($i, $e);
            $i = $e;
            next;
        }
        if ($c eq '$' && $rest =~ /^\$#(?:[{\$*]|\w)/) { $i += 2; $last = '$'; next }
        if ($c eq '$' && $rest =~ /^\$[\x27"`;,.\/\\!&\@0-9]/) { $i += 2; $last = 'v'; next }
        if ($c eq '"' || $c eq "'" || $c eq '`') {
            my $e = $part->($i);
            $blank->($i + 1, $e - 1);
            $i = $e;
            $last = 'v';
            next;
        }
        refuse($i, "a heredoc is not translated") if $rest =~ /^<<(?:~|["\x27A-Za-z_])/;
        if ($c =~ /[A-Za-z_]/) {
            $rest = substr($src, $i, 200);
            my ($w) = $rest =~ /^(\w+(?:::\w+)*)/;
            my $before = substr($src, 0, $i) =~ /(\S{0,2})\s*\z/ ? $1 : '';
            my $after = substr($rest, length $w);
            if ($w =~ /^(?:q|qq|qw|qr|m|s|tr|y)$/
                && $before !~ /(?:[\$\@%&*]|->|::)\z/
                && !($last eq 'w' && $lastword =~ /^(?:sub|method)$/)
                && !($before =~ /\{\z/ && $after =~ /^\s*\}/)
                && $after =~ /^(\s*)([^\w\s=,;)])/) {
                my $at = $i + length($w) + length($1);
                my $e = $part->($at);
                if ($w =~ /^(?:s|tr|y)$/) {
                    if ($close{substr($src, $at, 1)}) {
                        my ($sp) = substr($src, $e) =~ /^(\s*)/;
                        $e = $part->($e + length $sp);
                    } else {
                        $e = $part->($e - 1);
                    }
                }
                $e++ while $e < $n && substr($src, $e, 1) =~ /[a-z]/ && $w ne 'qw' && $w ne 'q' && $w ne 'qq';
                $blank->($i + length $w, $e);
                $i = $e;
                $last = 'v';
                next;
            }
            $i += length $w;
            # `$map / 2`: a variable's name is no word before a `/`.
            $last = $before =~ /(?:[\$\@%&]|->)\z/ ? 'v' : 'w';
            $lastword = $w;
            next;
        }
        if ($c eq '/') {
            my $regex = $last eq '' || $last =~ /^[(,=~!{};\[?:&|]$/
                || ($last eq 'w' && $lastword =~ /^(?:split|grep|map|and|or|not|if|unless|while|until|return|say|print|push|unshift|join)$/);
            if ($regex) {
                my $e = $part->($i);
                $e++ while $e < $n && substr($src, $e, 1) =~ /[a-z]/;
                $blank->($i + 1, $e - 1);
                $i = $e;
                $last = 'v';
                next;
            }
        }
        if ($c eq '{') {
            my $prev = substr($src, 0, $i) =~ /(\S)\s*\z/ ? $1 : '';
            push @braces, ($last eq 'v' || $prev =~ /[>\]}\$\@%]/) ? 1 : 0;
        }
        if ($c eq '}' && pop @braces) { $last = 'v'; $i++; next }
        $last = $c unless $c =~ /\s/;
        $i++;
    }
}

# Brackets of code, matched: $match{open} = close and back.
my %match;
{
    my @stack;
    while ($code =~ /([{}])/g) {
        my $p = pos($code) - 1;
        if ($1 eq '{') { push @stack, $p }
        else {
            refuse($p, "a `}` with no `{`") unless @stack;
            my $o = pop @stack;
            $match{$o} = $p;
        }
    }
    refuse($stack[-1], "a `{` with no `}`") if @stack;
}

# A balanced `( ... )` of code from $at; the position after its `)`.
sub parens ($at) {
    my $depth = 0;
    for my $k ($at .. length($code) - 1) {
        my $c = substr($code, $k, 1);
        $depth++ if $c eq '(';
        $depth-- if $c eq ')';
        return $k + 1 if $depth == 0;
    }
    refuse($at, "unbalanced brackets");
}

sub depth_at ($p) {
    my $d = 0;
    for my $o (keys %match) { $d++ if $o < $p && $match{$o} > $p }
    return $d;
}

my %REPRS = map { $_ => 1 } qw(SCALAR ARRAY HASH CODE);
my %repr;      # a class's representation, its own or inherited
my @edits;     # [position, length, replacement]
# A replacement keeps the lines it replaces: what it has fewer of, it adds
# at its end, so every line after it is where it was.
sub edit ($at, $len, $with) {
    my $had = () = substr($src, $at, $len) =~ /\n/g;
    my $has = () = $with =~ /\n/g;
    refuse($at, "internal: a replacement with more lines than it replaces") if $has > $had;
    push @edits, [$at, $len, $with . ("\n" x ($had - $has))];
}

while ($code =~ /(?<![\$\@%&>:])\bclass\s+([A-Za-z_]\w*(?:::\w+)*)\b/g) {
    my ($name, $at) = ($1, $-[0]);
    my $after = pos($code);
    # The attributes and the block, `class NAME :a(..) :b(..) {`.
    my $k = $after;
    my %attr;
    while (1) {
        my ($sp) = substr($code, $k) =~ /^(\s*)/;
        $k += length $sp;
        last unless substr($code, $k, 1) eq ':';
        my ($a) = substr($code, $k + 1) =~ /^(\w+)/ or refuse($k, "an attribute this does not read");
        $k += 1 + length $a;
        my $v;
        if (substr($code, $k, 1) eq '(') {
            my $e = parens($k);
            $v = substr($src, $k + 1, $e - $k - 2);
            $k = $e;
        }
        refuse($k, "`:$a` twice on class $name") if exists $attr{$a};
        $attr{$a} = $v;
    }
    my $parent = $attr{isa};
    $parent =~ s/^\s+|\s+$//g if defined $parent;
    my $own = $attr{repr};
    $own =~ s/^\s+|\s+$//g if defined $own;
    my $r;
    if (defined $own) {
        refuse($at, "`:repr($own)`: the representations are SCALAR, ARRAY, HASH and CODE") unless $REPRS{$own};
        refuse($at, "class $name has `:repr` and `:isa`: a representation is the root class's") if defined $parent;
        $r = $own;
    } elsif (defined $parent && $repr{$parent}) {
        $r = $repr{$parent};
    }
    unless (defined $r) {
        next;    # a class as perl 5.42 has it: left alone
    }
    refuse($at, "class $name: `:does` in a class with a representation") if exists $attr{does};
    my @other = grep { !/^(?:repr|isa)$/ } keys %attr;
    refuse($at, "class $name: `:$other[0]` is not translated") if @other;
    my $open = $k;
    refuse($at, "class $name: no block (`class $name;` is not translated)") unless substr($code, $open, 1) eq '{';
    my $close = $match{$open};
    refuse($at, "class $name is not at the top level") if depth_at($at) != 0;
    $repr{$name} = $r;
    my $p = defined $parent ? "q[$parent]" : 'undef';
    edit($at, $open + 1 - $at,
        "package $name { BEGIN { __REPR__::declare(q[$name], " . (defined $own ? "q[$own]" : 'undef') . ", $p) }");

    # The class's own statements, one bracket in.
    my $body_from = $open + 1;
    my $seg = substr($code, $body_from, $close - $body_from);
    my @inner;    # [open, close] of each block at depth one, to skip
    for my $o (sort { $a <=> $b } grep { $_ > $open && $_ < $close } keys %match) {
        next if grep { $o > $_->[0] && $o < $_->[1] } @inner;
        push @inner, [$o, $match{$o}];
    }
    my $top = sub ($pos) { !grep { $pos > $_->[0] && $pos < $_->[1] } @inner };
    my @sigs;    # [from, to) of each method's signature
    while ($seg =~ /\b(field|method|ADJUST|my\s+method|__CLASS__)\b/g) {
        my ($what, $pos) = ($1, $body_from + $-[0]);
        next if substr($code, $body_from, $pos - $body_from) =~ /\b(?:method|sub)\s+\z/;
        if ($what eq '__CLASS__') {
            next if grep { $pos >= $_->[0] && $pos < $_->[1] } @sigs;
            refuse($pos, "`__CLASS__` outside a method or ADJUST") if $top->($pos);
            next;
        }
        next unless $top->($pos);
        refuse($pos, "class $name: `field` in a class with a representation") if $what eq 'field';
        if ($what eq 'ADJUST') {
            my $b = $pos + length 'ADJUST';
            $b++ while substr($code, $b, 1) =~ /\s/;
            refuse($pos, "ADJUST with no block") unless substr($code, $b, 1) eq '{';
            edit($pos, $b + 1 - $pos, 'BEGIN { __REPR__::adjust(__PACKAGE__, sub { my $self = shift;');
            edit($match{$b}, 1, '}) }');
            fix_body($b, $match{$b});
            next;
        }
        my $lexical = $what =~ /^my/;
        my $m = $pos + length $what;
        my ($sp, $mname) = substr($code, $m) =~ /^(\s+)(\w+)/
            or refuse($pos, "a method with no name is not translated");
        my $q = $m + length($sp) + length($mname);
        $q++ while substr($code, $q, 1) =~ /\s/;
        my $sig;
        if (substr($code, $q, 1) eq '(') {
            my $e = parens($q);
            push @sigs, [$q, $e];
            $sig = substr($src, $q + 1, $e - $q - 2);
            # `__CLASS__` in a default is the instance's class, as in the body.
            my $masked = substr($code, $q + 1, $e - $q - 2);
            my @at;
            push @at, $-[0] while $masked =~ /\b__CLASS__\b/g;
            substr($sig, $_, length '__CLASS__') = '(ref $self)' for reverse @at;
            $q = $e;
            $q++ while substr($code, $q, 1) =~ /\s/;
        }
        refuse($pos, "method $mname: only `method NAME (SIG) {` and `method NAME {` are translated")
            unless substr($code, $q, 1) eq '{';
        # A method is installed once the program is compiled (INIT), not
        # declared as `sub NAME`: perl warns `Ambiguous call resolved as
        # CORE::keys()` at a `keys %h` after a `sub keys`, and not after a
        # `method keys`. A `my method` is a `my sub`, which hides a builtin
        # of its name as a `my method` does.
        my $check = "__REPR__::check(\$self, __PACKAGE__, q[$mname]);";
        my $args = defined $sig
            ? '($self' . ($sig =~ /\S/ ? ", $sig" : '') . ") { $check"
            : "{ my \$self = shift; $check";
        if ($lexical) {
            edit($pos, $q + 1 - $pos, "my sub $mname $args");
        } else {
            edit($pos, $q + 1 - $pos, "BEGIN { __REPR__::method(__PACKAGE__, q[$mname], sub $args");
            edit($match{$q}, 1, '}) }');
        }
        fix_body($q, $match{$q});
    }
}

# Inside a method's or an ADJUST's block: `__CLASS__` is the instance's
# class, and a lexical method's call `$x->&m(...)` is `m($x, ...)`.
sub fix_body ($from, $to) {
    my $seg = substr($code, $from, $to - $from);
    my @subs;    # the blocks of the subs within it
    while ($seg =~ /\bsub\b/g) {
        my $k = $from + $+[0];
        $k++ while substr($code, $k, 1) =~ /\s/;
        $k++ while substr($code, $k, 1) =~ /\w/;
        $k++ while substr($code, $k, 1) =~ /\s/;
        if (substr($code, $k, 1) eq '(') { $k = parens($k); $k++ while substr($code, $k, 1) =~ /\s/ }
        push @subs, [$k, $match{$k}] if substr($code, $k, 1) eq '{';
    }
    while ($seg =~ /\b__CLASS__\b/g) {
        my $at = $from + $-[0];
        refuse($at, "`__CLASS__` in a sub within a method or ADJUST (perl's class refuses it)")
            if grep { $at > $_->[0] && $at < $_->[1] } @subs;
        edit($at, length '__CLASS__', '(ref $self)');
    }
    # A chain from a variable, `$x->&a(A)->&b`, is `b(a($x, A))`.
    my $done = 0;
    while ($seg =~ /(\$\w+)(?=\s*->\s*&)/g) {
        my ($inv, $at) = ($1, $from + $-[0]);
        my $k = $from + $+[0];
        my $call = $inv;
        while (substr($code, $k) =~ /^(\s*->\s*&\s*)(\w+)(\s*)/) {
            my ($m, $len) = ($2, length($1) + length($2));
            my $p = $k + $len + length $3;
            if (substr($code, $p, 1) eq '(') {
                my $e = parens($p);
                my $inner = substr($src, $p + 1, $e - $p - 2);
                $call = "$m($call" . ($inner =~ /\S/ ? ", $inner" : '') . ')';
                $k = $e;
            } else {
                $call = "$m($call)";
                $k += $len;
            }
            $done++;
        }
        refuse($at, "a lexical method's call over lines is not translated") if substr($src, $at, $k - $at) =~ /\n/;
        edit($at, $k - $at, $call);
        pos($seg) = $k - $from;
    }
    my $all = () = $seg =~ /->\s*&/g;
    refuse($from, "a `->&` call on what is not a variable is not translated") if $all != $done;
}

# Only a class with a representation was touched; a program with none is
# translated to itself.
my $out = $src;
{
    my @by = sort { $a->[0] <=> $b->[0] } @edits;
    for my $k (1 .. $#by) {
        refuse($by[$k][0], "two rewrites overlap here (a `->&` call with `__CLASS__` or another in it)")
            if $by[$k - 1][0] + $by[$k - 1][1] > $by[$k][0];
    }
}
for my $e (sort { $b->[0] <=> $a->[0] } @edits) {
    substr($out, $e->[0], $e->[1]) = $e->[2];
}
exit(print($out) ? 0 : 2) unless %repr;

(my $file = $path) =~ s/"/\\"/g;
print <<'SUPPORT', qq{#line 1 "$file"\n}, $out;
#line 1 "repr-referee support"
package __REPR__ {
    use v5.42;
    my (%repr, %parent, %adjust);
    sub declare ($name, $own, $parent) {
        $repr{$name} = $own // $repr{$parent};
        $parent{$name} = $parent;
        no strict 'refs';
        if (defined $parent) { @{"${name}::ISA"} = ($parent) }
        else { *{"${name}::new"} = \&new }
    }
    sub adjust ($name, $code) { push @{ $adjust{$name} }, $code }
    my @methods;
    sub method ($class, $name, $code) {
        die qq{Method $name redefined in "$class"\n} if grep { $_->[0] eq $class && $_->[1] eq $name } @methods;
        # (Not named by Sub::Util: loading it would put List::Util, Exporter
        # and XSLoader into a run that has none of them; build review 6.)
        push @methods, [$class, $name, $code];
    }
    INIT {
        no strict 'refs';
        *{"$_->[0]::$_->[1]"} = $_->[2] for @methods;
    }
    sub check ($self, $class, $method) {
        die qq{Cannot invoke method "$method" on a non-instance\n} unless builtin::blessed $self;
        die sprintf(qq{Cannot invoke a method of "%s" on an instance of "%s"\n}, $class, ref $self)
            unless UNIVERSAL::isa($self, $class);    # not `isa`, which calls a class's own isa (build review 8)
        return;    # an empty method's value is its last statement's: this, if it gave one
    }
    sub new {
        my $class = shift;
        die qq{new is called on a class's name (D173)\n} if ref $class;
        my $r = $repr{$class} // die qq{"$class" is no class with a representation\n};
        my $self;
        if ($r eq 'SCALAR') {
            die sprintf(qq{"%s" takes one value, not %d\n}, $class, scalar @_) unless @_ == 1;
            my $v = $_[0];
            $self = \$v;
        } elsif ($r eq 'ARRAY') {
            $self = [@_];
        } elsif ($r eq 'HASH') {
            die qq{An odd number of values for "$class"\n} if @_ % 2;
            my %seen;
            for (my $i = 0; $i < @_; $i += 2) {
                die qq{An undef key for "$class"\n} unless defined $_[$i];
                die qq{A reference as a key for "$class"\n} if ref $_[$i];
                die qq{"$_[$i]" twice for "$class"\n} if $seen{ $_[$i] }++;
            }
            $self = {@_};
        } else {
            die qq{"$class" takes one code reference\n}
                unless @_ == 1 && ref $_[0] && builtin::reftype($_[0]) eq 'CODE';
            my $f = $_[0];
            $self = sub { goto &$f };
        }
        bless $self, $class;
        my @chain;
        for (my $c = $class; defined $c; $c = $parent{$c}) { unshift @chain, $c }
        for my $c (@chain) { $_->($self) for @{ $adjust{$c} // [] } }
        return $self;
    }
}
SUPPORT
