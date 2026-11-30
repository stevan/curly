# bench: port
# sizes: 40000 80000 160000
# grey-static's Stream (examples/grey-stream.pl), pulled: a log of SIZE
# lines made, parsed with a match, filtered, keyed and reduced to a total
# for each method and route. bench/grey-flow.pl does the same work pushed.
# Made by tools/grey-bench.py from bench/grey/stream.pl and the classes of
# examples/grey-stream.pl, with bench/grey/logs.pl: edit those, not this, and run `make grey-bench`.
use v5.42;
use experimental 'class';

# ---- functional/, as examples/grey-functional.pl has them

# bend: grey::static::error's Error class is not ported (Stevan: not
# wanted); the port's own has the one class method the classes call
class Error {
    sub throw ($class, %opts) { die "$opts{message}: $opts{hint}\n" }
}

class Supplier {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Supplier",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method get { return $f->(); }
}

class Function {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Function",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method apply ($t) { return $f->($t); }

    method curry    ($t) { Supplier ->new( f => sub      { return $f->($t) } ) }
    method compose  ($g) { __CLASS__->new( f => sub ($t) { return $f->($g->apply($t)) } ) }
    method and_then ($g) { __CLASS__->new( f => sub ($t) { return $g->apply($f->($t)) } ) }
}

class BiFunction {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for BiFunction",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method apply ($t, $u) { return $f->($t, $u); }

    method curry    ($t) { Function ->new( f => sub ($u)     { return $f->($t, $u) } ) }
    method rcurry   ($u) { Function ->new( f => sub ($t)     { return $f->($t, $u) } ) }
    method and_then ($g) { __CLASS__->new( f => sub ($t, $u) { return $g->apply($f->($t, $u)) } ) }
}

class Predicate {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Predicate",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method test ($t) { return (!!$f->($t)); }

    method not      { __CLASS__->new( f => sub ($t) { return !(!!$f->($t)) } ) }
    method and ($p) { __CLASS__->new( f => sub ($t) { return (!!$f->($t)) && (!!$p->test($t)) } ) }
    method or  ($p) { __CLASS__->new( f => sub ($t) { return (!!$f->($t)) || (!!$p->test($t)) } ) }
}

class Consumer {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Consumer",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method accept($t) { $f->($t); return }

    method and_then ($g) {
        __CLASS__->new( f => sub ($t) { $f->($t); $g->accept($t); return } )
    }
}

class BiConsumer {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for BiConsumer",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method accept($t, $u) { $f->($t, $u); return }

    method and_then ($g) {
        __CLASS__->new( f => sub ($t, $u) { $f->($t, $u); $g->accept($t, $u); return } )
    }
}

# ---- Stream/Source.pm

class Stream::Source {
    method     next { ... }
    method has_next { ... }
}

# ---- Stream/Operation.pm

class Stream::Operation {}

class Stream::Operation::Node :isa(Stream::Operation) {
    method     next { ... }
    method has_next { ... }
}

class Stream::Operation::Terminal :isa(Stream::Operation) {
    method apply { ... }
}

# ---- Stream/Source/FromArray.pm

class Stream::Source::FromArray :isa(Stream::Source) {
    field $array :param :reader;
    field $index = 0;

    ADJUST {
        Error->throw(
            message => "Invalid 'array' parameter for Stream::Source::FromArray",
            hint => "Expected an ARRAY reference, got: " . (ref($array) || 'scalar')
        ) unless ref($array) eq 'ARRAY';
    }

    method     next { $array->[$index++]  }
    method has_next { $index < scalar $array->@* }
}

# ---- Stream/Source/FromArray/OfStreams.pm

class Stream::Source::FromArray::OfStreams :isa(Stream::Source) {
    field $sources :param;

    field $index = 0;

    method next { $sources->[$index]->next }

    method has_next {
        until ($sources->[$index]->has_next) {
            return false if ++$index > $#{$sources};
        }
        return true;
    }
}

# ---- Stream/Source/FromIterator.pm

class Stream::Source::FromIterator :isa(Stream::Source) {
    field $seed     :param;
    field $next     :param;
    field $has_next :param;

    field $current;
    ADJUST {
        # bend: blessed($next) && $next->can('apply'), and ->can('test') below (T416)
        Error->throw(
            message => "Invalid 'next' parameter for Stream::Source::FromIterator",
            hint => "Expected a Function object or CODE reference"
        ) unless ($next isa Function) || ref($next) eq 'CODE';

        if (defined $has_next) {
            Error->throw(
                message => "Invalid 'has_next' parameter for Stream::Source::FromIterator",
                hint => "Expected a Predicate object or CODE reference"
            ) unless ($has_next isa Predicate) || ref($has_next) eq 'CODE';
        }
        $current = $seed;
    }

    method     next { $current = $next->apply($current) }
    method has_next {
        return true unless defined $has_next;
        return $has_next->test($current);
    }
}

# ---- Stream/Source/FromRange.pm

class Stream::Source::FromRange :isa(Stream::Source) {
    field $start :param :reader;
    field $end   :param :reader;
    field $step  :param :reader = 1;

    field $current;
    ADJUST {
        Error->throw(
            message => "Invalid 'start' parameter for Stream::Source::FromRange",
            hint => "Expected a number, got: " . (defined $start ? "'$start'" : "undef")
        ) unless defined $start && $start =~ /^-?\d+(?:\.\d+)?$/;

        Error->throw(
            message => "Invalid 'end' parameter for Stream::Source::FromRange",
            hint => "Expected a number, got: " . (defined $end ? "'$end'" : "undef")
        ) unless defined $end && $end =~ /^-?\d+(?:\.\d+)?$/;

        Error->throw(
            message => "Invalid 'step' parameter for Stream::Source::FromRange",
            hint => "Step must be a non-zero number, got: " . (defined $step ? "'$step'" : "undef")
        ) unless defined $step && $step =~ /^-?\d+(?:\.\d+)?$/ && $step != 0;

        $current = $start;
    }

    method next {
        my $next = $current;
        $current += $step;
        return $next;
    }

    method has_next { $current <= $end }
}

# ---- Stream/Source/FromSupplier.pm

class Stream::Source::FromSupplier :isa(Stream::Source) {
    field $supplier :param :reader;

    method next { $supplier->get }
    method has_next { true }
}

# ---- Stream/Operation/Buffered.pm

class Stream::Operation::Buffered :isa(Stream::Operation::Node) {
    field $source :param;

    field @buffer    :reader;
    field $buffering :reader = false;

    field @replay;

    method start_buffering { $buffering = true  }
    method stop_buffering  { $buffering = false }

    method clear_buffer { @buffer = () }
    method flush_buffer {
        my @temp = @buffer;
        $self->clear_buffer;
        return @temp;
    }

    method rewind { @replay = $self->flush_buffer }

    method next {
        return shift @replay if @replay;

        my $val = $source->next;
        push @buffer => $val if $buffering;
        return $val;
    }

    method has_next {
        @replay || $source->has_next
    }
}

# ---- Stream/Operation/Collect.pm

class Stream::Operation::Collect :isa(Stream::Operation::Terminal) {
    field $source      :param;
    field $accumulator :param;

    method apply {
        while ($source->has_next) {
            my $next = $source->next;
            $accumulator->accept($next);
        }
        return $accumulator->result;
    }
}

# ---- Stream/Operation/Every.pm

class Stream::Operation::Every :isa(Stream::Operation::Node) {
    field $source :param :reader;
    field $stride :param :reader;
    field $event  :param :reader;

    field $seen = -1;

    method next {
        my $next = $source->next;
        if (++$seen >= $stride) {
            $event->accept($next);
            $seen = 0;
        }
        return $next;
    }

    method has_next { $source->has_next }
}

# ---- Stream/Operation/FlatMap.pm

class Stream::Operation::FlatMap :isa(Stream::Operation::Node) {
    field $source :param :reader;
    field $mapper :param :reader;

    field $current;
    field $next;

    method next { $next }

    method has_next {
        # bend: $self->_populate_current or return false if not defined $current; (D260)
        if (not defined $current) {
            return false unless $self->_populate_current;
        }
        while (true) {
            if ($current->has_next) {
                $next = $current->next;
                return true;
            }
            else {
                $self->_populate_current
                    or return false;
            }
        }
    }

    method _populate_current {
        if ($source->has_next) {
            my $x = $source->next;
            my $s = $mapper->apply( $x );
            $current = $s->source;
            return true;
        }
        else {
            return false;
        }
    }
}

# ---- Stream/Operation/Flatten.pm

class Stream::Operation::Flatten :isa(Stream::Operation::Node) {
    field $source  :param;
    field $flatten :param;

    field $next;
    field @stack;

    method next { shift @stack }

    method has_next {
        return true if @stack;
        while ($source->has_next) {
            push @stack => $flatten->apply( $source->next );
            return true if @stack;
        }
        return false;
    }
}

# ---- Stream/Operation/ForEach.pm

class Stream::Operation::ForEach :isa(Stream::Operation::Terminal) {
    field $source   :param;
    field $consumer :param;

    method apply {

        while ($source->has_next) {
            $consumer->accept($source->next);
        }
        return;
    }
}

# ---- Stream/Operation/Gather.pm

class Stream::Operation::Gather :isa(Stream::Operation::Node) {
    field $source :param;
    field $init   :param;
    field $reduce :param;
    field $finish :param = undef;

    field $acc;
    field $next;

    ADJUST {
        $acc = $init->get;
    }

    method next { $finish ? $finish->apply($next) : $next }

    method has_next {
        $next = undef;

        my $seen = 0;
        while ($source->has_next) {
            $seen++;
            my $candidate = $source->next;
            if ( $reduce->apply($candidate, $acc) ) {
                $next = $acc;
                $acc  = $init->get;
                return true;
            }
        }
        if (!(defined $next) && $seen != 0) {
            $next = $acc;
            return true;
        }
        return false;
    }
}

# ---- Stream/Operation/Grep.pm

class Stream::Operation::Grep :isa(Stream::Operation::Node) {
    field $source    :param;
    field $predicate :param;

    field $next;

    method next { $next }

    method has_next {
        return false unless $source->has_next;
        $next = $source->next;
        until ($predicate->test($next)) {
            return false unless $source->has_next;
            $next = $source->next;
        }
        return true;
    }
}

# ---- Stream/Operation/Map.pm

class Stream::Operation::Map :isa(Stream::Operation::Node) {
    field $source :param;
    field $mapper :param;

    method next     { $mapper->apply( $source->next ) }
    method has_next { $source->has_next }
}

# ---- Stream/Operation/Match.pm

class Stream::Operation::Match :isa(Stream::Operation::Terminal) {
    field $matcher  :param :reader;
    field $source   :param :reader;

    method apply {
        my $current = $matcher;
        while ($source->has_next) {
            my $op = $source->next;

            if ($current->is_match($op)) {
                if ($current->has_next) {
                    $current = $current->next;
                }
                else {
                    return $current->match_found($op);
                }
            }
            else {
                last;
            }
        }
        return;
    }
}

# ---- Stream/Operation/Peek.pm

class Stream::Operation::Peek :isa(Stream::Operation::Node) {
    field $source   :param;
    field $consumer :param;

    method next {
        my $val = $source->next;
        $consumer->accept( $val );
        return $val;
    }

    method has_next { $source->has_next }
}

# ---- Stream/Operation/Recurse.pm

class Stream::Operation::Recurse :isa(Stream::Operation::Node) {
    field $source      :param :reader;
    field $can_recurse :param :reader;
    field $recurse     :param :reader;

    field $next;
    field @stack;

    ADJUST {
        push @stack => $source;
    }

    method next { $next }

    method has_next {
        while (@stack) {
            if ($stack[-1]->has_next) {
                my $candidate = $stack[-1]->next;
                if ( $can_recurse->test( $candidate ) ) {
                    push @stack => $recurse->apply($candidate);
                }

                $next = $candidate;
                return true;
            }
            else {
                pop @stack;
                next;
            }
        }
        return false;
    }

}

# ---- Stream/Operation/Reduce.pm

class Stream::Operation::Reduce :isa(Stream::Operation::Terminal) {
    field $source  :param;
    field $initial :param;
    field $reducer :param;

    method apply {
        my $acc = $initial;
        while ($source->has_next) {
            $acc = $reducer->apply($source->next, $acc);
        }
        return $acc;
    }
}

# ---- Stream/Operation/Take.pm

class Stream::Operation::Take :isa(Stream::Operation::Node) {
    field $source :param;
    field $amount :param;

    field $taken = 0;
    field $next = undef;

    method next { $next }

    method has_next {
        return false if $taken >= $amount;
        return false unless $source->has_next;
        $next = $source->next;
        $taken++;
        return true;
    }
}

# ---- Stream/Operation/TakeUntil.pm

class Stream::Operation::TakeUntil :isa(Stream::Operation::Node) {
    field $source    :param;
    field $predicate :param;

    field $done = false;
    field $next = undef;

    method next { $next }

    method has_next {
        return false if $done || !$source->has_next;
        $next = $source->next;
        $done = $predicate->test($next);
        return true;
    }
}

# ---- Stream/Operation/When.pm

class Stream::Operation::When :isa(Stream::Operation::Node) {
    field $source    :param;
    field $consumer  :param;
    field $predicate :param;

    method next {
        my $val = $source->next;
        $consumer->accept( $val ) if $predicate->test( $val );
        return $val;
    }

    method has_next { $source->has_next }
}

# ---- Stream/Match.pm

class Stream::Match {
    field $predicate :param :reader;

    field $next      :param = undef;
    field $skippable :param = false;
    field $on_match  :param = undef;

    field $was_skipped = false;

    method set_next ($n) { $next = $n }

    method has_next {
        return false unless defined $next;
        return $next->has_next if $was_skipped;
        return true;
    }

    method next {
        if ($was_skipped) {
            $was_skipped = false;
            return $next->next;
        }
        return $next;
    }

    method match_found ($op) { $on_match ? $on_match->apply($op) : $op }

    method matches ($op) { $predicate->test($op) }

    method is_match ($op) {
        return true  if $self->matches($op);
        return false unless $next;
        if ($skippable) {
            if ($next->is_match($op)) {
                $was_skipped = true;
                return true;
            }
        }
        return false;
    }
}

# ---- Stream/Match/Builder.pm

class Stream::Match::Builder {
    field $match_root;
    field $current_match;

    method build_matcher (%opts) {
        $opts{on_match} = Function->new( f => $opts{on_match} )
            unless blessed $opts{on_match};

        $opts{predicate} = Predicate->new( f => $opts{predicate} )
            unless blessed $opts{predicate};

        # bend, the tests' own: the oracle reads a whole hash passed whole as an
        # order shown (t/checks.py, hash_order_shown), so its pairs are sorted
        return Stream::Match->new( map { ($_ => $opts{$_}) } sort keys %opts );
    }

    method build { $match_root }

    # bend: each die on one line, as it was over two (D150)
    method starts_with (%opts) {
        die "Cannot call 'starts_with' twice" if defined $match_root;
        $match_root    = $self->build_matcher(map { ($_ => $opts{$_}) } sort keys %opts);
        $current_match = $match_root;
        $self;
    }

    method followed_by(%opts) {
        die "Cannot call 'followed_by' without calling 'starts_with' first" unless defined $current_match;
        $current_match->set_next( $self->build_matcher(map { ($_ => $opts{$_}) } sort keys %opts) );
        $current_match = $current_match->next;
        $self;
    }

    method matches_on (%opts) {
        die "Cannot call 'matches_on' without calling 'starts_with' first" unless defined $current_match;
        $current_match->set_next( $self->build_matcher(map { ($_ => $opts{$_}) } sort keys %opts) );
        $current_match = $current_match->next;
        $self;
    }
}

# ---- Stream/Collectors.pm

# bend: package Stream::Collectors, two subs called as class methods, is a
# class (package, step 18; class methods, D323)
class Stream::Collectors {

    sub ToList { Stream::Collectors::Accumulator->new }

    sub JoinWith($, $sep='') {
        Stream::Collectors::Accumulator->new(
            finisher => sub (@acc) { join $sep, @acc }
        )
    }

}

class Stream::Collectors::Accumulator {
    field $finisher :param = undef;
    field @acc;

    method accept ($arg) { push @acc => $arg; return; }

    method result { $finisher ? $finisher->( @acc ) : @acc }
}

# ---- Stream.pm

class Stream {
    # bend: flat_map_as, which names its class by a value, is left out (D173),
    # as are throttle, debounce and timeout, which want the concurrency classes
    field $source :param :reader;
    field $prev   :param :reader = undef;

    field $on_open;
    field $on_close;

    method is_head { not defined $prev }

    method has_on_open  { defined $on_open  }
    method has_on_close { defined $on_close }

    method call_on_open  {
        $on_open ->accept( $self );
        return;
    }
    method call_on_close {
        $on_close->accept( $self );
        return;
    }

    method on_open  ($f) {
        $on_open = blessed $f ? $f : Consumer->new( f => $f );
        return $self;
    }
    method on_close ($f) {
        $on_close = blessed $f ? $f : Consumer->new( f => $f );
        return $self;
    }
    sub of ($class, @list) {

        @list = $list[0]->@*
            if scalar @list == 1 && ref $list[0] eq 'ARRAY';
        $class->new(
            source => Stream::Source::FromArray->new( array => \@list )
        )
    }
    sub generate ($class, $f) {

        $class->new(
            source => Stream::Source::FromSupplier->new(
                supplier => blessed $f ? $f : Supplier->new(
                    f => $f
                )
            )
        )
    }
    sub range ($class, $start, $end, $step=1) {

        $class->new(
            source => Stream::Source::FromRange->new(
                start => $start,
                end   => $end,
                step  => $step,
            )
        )
    }
    sub iterate ($class, $seed, @args) {

        my ($next, $has_next);

        if (scalar @args == 1) {
            $next = blessed $args[0] ? $args[0]
                    : Function->new( f => $args[0] );
        }
        else {
            $has_next = blessed $args[0] ? $args[0]
                      : Predicate->new( f => $args[0] );
            $next     = blessed $args[1] ? $args[1]
                      : Function->new( f => $args[1] );
        }

        $class->new(
            source => Stream::Source::FromIterator->new(
                seed     => $seed,
                next     => $next,
                has_next => $has_next,
            )
        )
    }

    # bend: map $_->source, @sources (D85)
    sub concat ($class, @sources) {

        $class->new(
            source => Stream::Source::FromArray::OfStreams->new(
                sources => [ map { $_->source } @sources ]
            )
        )
    }

    # bend: my sub execute ($self, $terminal), called with $self first (my sub, D160)
    my method execute ($terminal) {

        my (@open, @close);

        my $s = $self;
        while (defined $s) {
            unshift @open  => $s if $s->has_on_open;
            push    @close => $s if $s->has_on_close;
            $s = $s->prev;
        }

        return $terminal->apply if !@open && !@close;

        $_->call_on_open foreach @open;
        return $terminal->apply if !@close;

        my @result = $terminal->apply;
        $_->call_on_close foreach @close;

        return @result; # bend: wantarray ? @result : $result[0] (D18)
    }

    method reduce ($init, $f) {
        $self->&execute(Stream::Operation::Reduce->new(
                source  => $source,
                initial => $init,
                reducer => blessed $f ? $f : BiFunction->new(
                    f => $f
                )
            )
        )
    }

    method foreach ($f) {
        $self->&execute(Stream::Operation::ForEach->new(
                source   => $source,
                consumer => blessed $f ? $f : Consumer->new(
                    f => $f
                )
            )
        )
    }

    method collect ($acc) {
        $self->&execute(Stream::Operation::Collect->new(
                source      => $source,
                accumulator => $acc
            )
        )
    }

    method match ($matcher) {
        $self->&execute(Stream::Operation::Match->new(
                source  => $source,
                matcher => $matcher,
            )
        )
    }

    method gather ($init, $reduce, $finish=undef) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Gather->new(
                source => $source,
                init   => blessed $init   ? $init   : Supplier->new( f => $init   ),
                reduce => blessed $reduce ? $reduce : BiFunction->new( f => $reduce ),
                ($finish ?
                    (finish => blessed $finish ? $finish : Function->new( f => $finish ))
                    : ()),
            )
        )
    }

    method flatten ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Flatten->new(
                source  => $source,
                flatten => blessed $f ? $f : Function->new(
                    f => $f
                )
            )
        )
    }

    method flat_map ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::FlatMap->new(
                source => $source,
                mapper => blessed $f ? $f : Function->new(
                    f => $f
                )
            )
        )
    }

    method recurse ($can_recurse, $recurse) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Recurse->new(
                source      => $source,
                can_recurse => blessed $can_recurse ? $can_recurse : Predicate->new( f => $can_recurse ),
                recurse     => blessed $recurse     ? $recurse     : Function ->new( f => $recurse ),
            )
        )
    }

    method every ($stride, $f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Every->new(
                source  => $source,
                stride  => $stride,
                event   => blessed $f ? $f : Consumer->new(
                    f => $f
                )
            )
        )
    }

    method take ($amount) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Take->new(
                source => $source,
                amount => $amount,
            )
        )
    }

    method take_until ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::TakeUntil->new(
                source    => $source,
                predicate => blessed $f ? $f : Predicate->new(
                    f => $f
                )
            )
        )
    }

    method when ($predicate, $f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::When->new(
                source    => $source,
                consumer  => blessed $f ? $f : Consumer->new(
                    f => $f
                ),
                predicate => blessed $predicate
                    ? $predicate
                    : Predicate->new( f => $predicate )
            )
        )
    }

    method map ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Map->new(
                source => $source,
                mapper => blessed $f ? $f : Function->new(
                    f => $f
                )
            )
        )
    }

    method grep ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Grep->new(
                source    => $source,
                predicate => blessed $f ? $f : Predicate->new(
                    f => $f
                )
            )
        )
    }

    method peek ($f) {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Peek->new(
                source   => $source,
                consumer => blessed $f ? $f : Consumer->new(
                    f => $f
                )
            )
        )
    }

    method buffered {
        __CLASS__->new(
            prev   => $self,
            source => Stream::Operation::Buffered->new( source => $source )
        )
    }

}

# ---- bench/grey/logs.pl: the log that grey-stream and grey-flow both read,
# a line made from its number so that both see the same lines, and the
# steps of the pipeline, so that both do the same work.
my @METHODS  = qw(GET GET GET GET POST POST PUT DELETE);
my @ROUTES   = qw(users orders items health search carts);
my @STATUSES = (200, 200, 200, 200, 201, 204, 301, 304, 404, 500);

sub log_line ($i) {
    my $h = ($i * 2654435761) % 4294967296;
    my $method = $METHODS[$h % 8];
    my $route  = $ROUTES[($h >> 3) % 6];
    my $id     = ($h >> 6) % 1000;
    my $status = $STATUSES[($h >> 16) % 10];
    my $ms     = 1 + ($h >> 20) % 900;
    return "$method /$route/$id $status ${ms}ms";
}

# bend: $1 to $5 (D228): a match in a list gives what it captured
sub parse_line ($line) {
    my @fields = $line =~ /^(\w+) \/(\w+)\/(\d+) (\d+) (\d+)ms$/;
    return @fields ? \@fields : undef;
}

sub served ($r) { return $r->[3] < 500 }

sub keyed ($r) { return ["$r->[0] $r->[1]", $r->[4], $r->[3] >= 400 ? 1 : 0] }

sub tally ($totals, $k) {
    $totals->{$k->[0]} = [0, 0, 0] unless exists $totals->{$k->[0]};
    my $t = $totals->{$k->[0]};
    $t->[0]++;
    $t->[1] += $k->[1];
    $t->[2] += $k->[2];
    return $totals;
}

sub show_totals ($totals) {
    for my $k (sort keys $totals->%*) {
        my $t = $totals->{$k};
        printf "%-14s %7d %10d %6d %7.2f\n", $k, $t->[0], $t->[1], $t->[2], $t->[1] / $t->[0];
    }
}

# ---- the scenario
my $n = 0 + (shift(@ARGV) // 1000);
my $totals = Stream->range(1, $n)
    ->map(\&log_line)
    ->map(\&parse_line)
    ->grep(\&served)
    ->map(\&keyed)
    ->reduce({}, sub ($k, $acc) { tally($acc, $k) });
show_totals($totals);
