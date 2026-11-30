# grey-static's concurrency, Flow: errors, cancellation, completion, backpressure, and publishers combined: from stevan/grey-static (a2f7ad5),
# lib/grey/static/concurrency/util/ and reactive/ (the classes, the same in
# each of grey-executor, grey-flow and grey-flow-more), with the tests of
# t/grey/static/04-concurrency/ 014 to 018, 040 and 041. Not the actors, which wait for
# step 29 (BENDS.md says why).
# The classes are grey-static's text but for the bends (D8), each marked
# "bend:" where it is and recorded in examples/BENDS.md, "grey-static's
# concurrency": above all, ScheduledExecutor's clock is a simulation, so
# that waiting moves it on and perl and the language see the same times;
# besides, @$x is $x->@* (D108, 9 places) and split is a match's capture
# (step 20, 3 places, in the debugging strings), neither marked. The
# functional classes are as examples/grey-functional.pl has them, and the
# Error class is the port's own. The tests are turned into calls of a
# small Test::More of the program's, by docs/briefs/grey-concurrency-tests.py;
# each check prints what it saw, and perl's run is the expected output.
# Besides the bends, four changes to ScheduledExecutor's timers, each
# marked "change:" and recorded in examples/BENDS.md (Stevan asked for the
# second): a wait just short of a millisecond is waited, which the
# simulated clock needs; and a count, a hash and a halving in place of
# three scans of every timer, so that n timers cost about n, not n squared.
use v5.42;
use experimental 'class';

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

my ($numeric_singleton, $alpha_singleton);

class Comparator {
    field $f :param :reader;

    ADJUST {
        Error->throw(
            message => "Invalid 'f' parameter for Comparator",
            hint => "Expected a CODE reference, got: " . (ref($f) || 'scalar')
        ) unless ref($f) eq 'CODE';
    }

    method compare ($l, $r) { return $f->($l, $r) }

    method reversed {
        __CLASS__->new( f => sub ($l, $r) {
            my $result = $f->($l, $r);
            return -1 if $result > 0;
            return  1 if $result < 0;
            return 0;
        })
    }

    # bend: state $singleton = $class->new(...) (state, D160): a variable of
    # the file, above the class
    sub numeric ($class) {
        $numeric_singleton = $class->new( f => sub ($l, $r) { $l <=> $r } ) unless defined $numeric_singleton;
        return $numeric_singleton;
    }

    sub alpha ($class) {
        $alpha_singleton = $class->new( f => sub ($l, $r) { $l cmp $r } ) unless defined $alpha_singleton;
        return $alpha_singleton;
    }
}

class Executor {
    field $next :param :reader = undef;

    field @callbacks;

    ADJUST {
        # Validate $next if provided via constructor
        # This ensures ALL assignments to $next go through validation
        $self->set_next($next);
    }

    method set_next ($n) {
        return $next = undef unless defined $n;

        # Check if setting this would create a cycle
        my $current = $n;
        my %seen;
        my $self_addr = refaddr($self);

        while ($current) {
            my $addr = refaddr($current);
            if ($addr == $self_addr) {
                die "Circular executor chain detected: setting next would create a cycle\n";
            }
            last if $seen{$addr}++;  # Stop if we hit an existing cycle (not involving $self)
            $current = $current->next;
        }

        $next = $n;
    }

    method remaining { scalar @callbacks }
    method is_done   { (scalar @callbacks == 0) ? 1 : 0 }

    method next_tick ($f) {
        push @callbacks => $f
    }

    method tick {
        return $next unless @callbacks;
        my @to_run = @callbacks;
        @callbacks = ();
        while (my $f = shift @to_run) {
            try {
                $f->();
            }
            catch ($e) {
                # Preserve remaining callbacks on exception
                unshift @callbacks, @to_run;
                die $e;  # Re-throw
            }
        }
        return $next;
    }

    method find_next_undone {
        my $current = $self;

        while ($current) {
            return $current if $current->remaining > 0;
            $current = $current->next;
        }
        return undef;
    }

    method run {
        my $t = $self;

        while (blessed $t && $t isa Executor) {
            $t = $t->tick;
            if (!$t) {
                $t = $self->find_next_undone;
            }
        }
        return;
    }

    method shutdown {
        $self->diag;
    }

    method collect_all {
        my @all;
        my $current = $self;

        while ($current) {
            push @all => $current;
            $current = $current->next;
        }

        return @all;
    }

    method diag {
        my @all = $self->collect_all;
        # TODO: do something here ...
    }

    method to_string {
        sprintf 'Executor[%d]' => refaddr $self;
    }
}

# Real-time executor with millisecond-precision scheduling
# Based on Yakt::System::Timers
class ScheduledExecutor :isa(Executor) {

    field $time;
    field $next_timer_id = 1;
    field @timers;  # Array of [end_time, id, callback, cancelled]
    # change: a count of the timers in @timers that are
    # not cancelled, so that _get_next_timer need not grep them all each time
    field $active = 0;
    field %by_id;  # change: id to timer, for cancel_scheduled

    ADJUST {
        # Initialize time to current monotonic clock
        $self->now;
    }

    # Get current monotonic time
    # bend: the monotonic clock of Time::HiRes, and its sleep, are a clock
    # of the executor's own, which waiting moves on (22d; a simulation, so
    # that perl and the language see the same times)
    field $clock = 1;
    method now {
        $time = $clock;
        return $time;
    }

    # Sleep for duration in seconds
    method wait ($duration) {
        $clock += $duration if $duration > 0;
    }

    # Check if there are active timers
    method has_active_timers {
        return !! @timers;
    }

    # Calculate end time for a timer given delay in milliseconds
    method _calculate_end_time ($delay_ms) {
        my $now      = $self->now;
        my $end_time = $now + ($delay_ms / 1000.0);  # Convert ms to seconds
        # Round to millisecond precision
        $end_time = int($end_time * 1000) * 0.001;
        return $end_time;
    }

    # Schedule callback with delay in milliseconds
    method schedule_delayed ($callback, $delay_ms) {
        my $timer_id = $next_timer_id++;
        my $end_time = $self->_calculate_end_time($delay_ms < 1 ? 1 : $delay_ms);

        my $timer = [$end_time, $timer_id, $callback, 0];  # [end_time, id, callback, cancelled]
        $active++;
        $by_id{$timer_id} = $timer;

        if (@timers == 0) {
            # Fast path: first timer
            push @timers, $timer;
        }
        elsif ($timers[-1][0] == $end_time) {
            # Same time as last timer - append
            push @timers, $timer;
        }
        elsif ($timers[-1][0] < $end_time) {
            # Fast path: append to end (common case)
            push @timers, $timer;
        }
        elsif ($timers[-1][0] > $end_time) {
            # Need to sort - insert in correct position
            # change: after the last timer due no later, as the stable sort
            # put it, found by halving rather than by sorting them all
            my ($lo, $hi) = (0, scalar @timers);
            while ($lo < $hi) {
                my $mid = int(($lo + $hi) / 2);
                if ($timers[$mid][0] <= $end_time) { $lo = $mid + 1 } else { $hi = $mid }
            }
            splice(@timers, $lo, 0, $timer);
        }

        return $timer_id;
    }

    # Cancel scheduled callback
    method cancel_scheduled ($timer_id) {
        # Mark as cancelled (lazy deletion)
        my $timer = $by_id{$timer_id};
        return 0 unless $timer;
        $active-- unless $timer->[3];
        $timer->[3] = 1;  # Set cancelled flag
        return 1;
    }

    # Get next timer, cleaning up cancelled ones
    # change: it grepped every timer at each call, and
    # the run loop calls it once for each timer that fires, so that n timers
    # waiting cost n squared; the count says the same, that all are cancelled
    method _get_next_timer {
        # All cancelled: clear them
        if ($active == 0) {
            @timers = ();
            %by_id = ();
        }

        return $timers[0];
    }

    # Calculate how long to wait for next timer
    method should_wait {
        my $wait = 0;

        if (my $next_timer = $self->_get_next_timer) {
            $wait = $next_timer->[0] - $time;
        }

        # Do not wait for negative values
        # change: `< 0.001` made a wait of the float
        # just under a millisecond 0 (1.025 - 1.024 is 0.000999...), and
        # the simulated clock, which moves only by waiting, then never
        # reached the timer: the run loop turned for ever
        if ($wait <= 0) {
            $wait = 0;
        }

        return $wait;
    }

    # Get all pending timers (ready to fire)
    method pending_timers {
        my $now = $self->now;

        my @pending;
        while (@timers && $timers[0][0] <= $now) {
            my $timer = shift @timers;
            $active-- unless $timer->[3];
            delete $by_id{$timer->[1]};
            push @pending, $timer;
        }

        return @pending;
    }

    # Execute a timer's callback
    method _execute_timer ($timer) {
        return if $timer->[3];  # Skip cancelled

        my $callback = $timer->[2];
        # bend: eval { } and $@ (D20)
        try {
            $callback->();
        }
        catch ($e) {
            chomp(my $error = $e);
            warn "Timer callback failed: $error\n";
        }
    }

    # Process pending timers
    method tick {
        return unless @timers;

        my @timers_to_run = $self->pending_timers;
        return unless @timers_to_run;

        foreach my $timer (@timers_to_run) {
            $self->_execute_timer($timer);
        }
    }

    # Override run() to use real time with waiting
    method run {
        while (!$self->is_done || @timers) {
            if ($ENV{DEBUG_EXECUTOR}) {
                say "[executor] Loop: is_done=", $self->is_done, ", timer_count=", scalar(@timers);
            }

            # Process any queued callbacks first before waiting
            if (!$self->is_done) {
                say "[executor] Processing tick" if $ENV{DEBUG_EXECUTOR};
                $self->SUPER::tick;  # Call Executor's tick
                next;
            }

            # No queued callbacks - check if we should wait for timers
            my $wait_duration = $self->should_wait;

            if ($wait_duration > 0) {
                say "[executor] Waiting ${wait_duration}s for next timer" if $ENV{DEBUG_EXECUTOR};
                $self->wait($wait_duration);
            }

            # Process pending timers
            $self->tick;

            # No queued callbacks and no timers - we're done
            if ($self->is_done && !@timers) {
                say "[executor] Done - no callbacks and no timers" if $ENV{DEBUG_EXECUTOR};
                last;
            }
        }
    }

    # For debugging
    method timer_count { scalar @timers }
    method current_time { $time * 1000 }  # Return milliseconds
}

class Promise {
    # bend: use constant IN_PROGRESS, RESOLVED and REJECTED (step 18): class
    # methods for those outside the class (D323), the strings inside it
    sub IN_PROGRESS ($class) { 'in progress' }
    sub RESOLVED    ($class) { 'resolved' }
    sub REJECTED    ($class) { 'rejected' }

    field $executor :param;

    field $result;
    field $error;

    field $status;
    field @resolved;
    field @rejected;

    ADJUST {
        Error->throw(
            message => "Invalid 'executor' parameter for Promise",
            hint => "Expected an Executor object, got: " . (ref($executor) || 'scalar')
        ) unless $executor isa Executor;

        $status = 'in progress';
    }

    method status   { $status }
    method result   { $result }
    method error    { $error  }
    method executor { $executor }

    method is_in_progress { $status eq 'in progress' }
    method is_resolved    { $status eq 'resolved'    }
    method is_rejected    { $status eq 'rejected'    }

    # bend: my sub wrap (D160) is promise_wrap, a sub of the program, after
    # the class (it sees no field, as perl's does not)


    method then ($then, $catch=undef) {
        my $p = __CLASS__->new( executor => $executor ); # bend: $self->new (D173)
        push @resolved => main::promise_wrap( $p, $then );
        push @rejected => main::promise_wrap( $p, $catch // sub ($e) { die "$e\n" } );
        $self->_notify unless $self->is_in_progress;
        $p;
    }

    method resolve ($_result) {
        Error->throw(
            message => "Cannot resolve promise",
            hint => "Promise is already $status"
        ) unless $status eq 'in progress';

        $status = 'resolved';
        $result = $_result;
        $self->_notify;
        $self;
    }

    method reject ($_error) {
        Error->throw(
            message => "Cannot reject promise",
            hint => "Promise is already $status"
        ) unless $status eq 'in progress';

        $status = 'rejected';
        $error  = $_error;
        $self->_notify;
        $self;
    }

    method _notify {

        my ($value, @cbs);

        if ($self->is_resolved) {
            $value = $result;
            @cbs   = @resolved;
        }
        elsif ($self->is_rejected) {
            $value = $error;
            @cbs   = @rejected;
        }
        else {
            die "Bad Notify State ($status)";
        }

        @resolved = ();
        @rejected = ();

        if ($executor) {
            $executor->next_tick(sub { $_->($value) foreach @cbs });
        }
        else {
            $_->($value) foreach @cbs;
        }
    }

    method timeout ($delay_ms, $scheduled_executor) {
        Error->throw(
            message => "Invalid executor for timeout",
            hint => "Expected a ScheduledExecutor, got: " . (ref($scheduled_executor) || 'scalar')
        ) unless $scheduled_executor isa ScheduledExecutor;

        my $timeout_promise = __CLASS__->new(executor => $scheduled_executor); # bend: $self->new (D173)
        my $timer_id;

        # Schedule timeout timer
        $timer_id = $scheduled_executor->schedule_delayed(
            sub {
                # Only timeout if original promise is still pending
                return unless $self->is_in_progress;
                $timeout_promise->reject("Timeout after ${delay_ms}ms");
            },
            $delay_ms
        );

        # Add handlers directly to avoid creating intermediate promise
        # This is critical for proper promise chaining
        push @resolved => sub ($value) {
            # Original promise resolved - cancel timeout and resolve timeout promise
            # Cancel happens first, before any callbacks run
            $scheduled_executor->cancel_scheduled($timer_id);
            return unless $timeout_promise->is_in_progress;
            $timeout_promise->resolve($value);
        };
        # bend: the parameter $error hid the field $error (D178, T430)
        push @rejected => sub ($err) {
            # Original promise rejected - cancel timeout and reject timeout promise
            $scheduled_executor->cancel_scheduled($timer_id);
            return unless $timeout_promise->is_in_progress;
            $timeout_promise->reject($err);
        };

        # If already settled, notify immediately
        $self->_notify unless $self->is_in_progress;

        return $timeout_promise;
    }

    sub delay ($class, $value, $delay_ms, $scheduled_executor) {
        Error->throw(
            message => "Invalid executor for delay",
            hint => "Expected a ScheduledExecutor, got: " . (ref($scheduled_executor) || 'scalar')
        ) unless $scheduled_executor isa ScheduledExecutor;

        my $promise = $class->new(executor => $scheduled_executor);

        $scheduled_executor->schedule_delayed(
            sub { $promise->resolve($value) },
            $delay_ms
        );

        return $promise;
    }

}

sub promise_wrap ($p, $then) {
    return sub ($value) {
        my ($result, $error);
        try {
            $result = $then->( $value );
        } catch ($e) {
            chomp $e;
            $error = $e;
        }

        if ($error) {
            $p->reject( $error );
            return;
        }

        if ( $result isa Promise ) {
            # Recursively flatten promises (handles deeply nested promises)
            my $flatten; $flatten = sub ($promise) {
                $promise->then(
                    sub ($inner) {
                        if ($inner isa Promise) {
                            $flatten->($inner);  # Continue flattening
                        } else {
                            $p->resolve($inner);  # Base case
                        }
                        ()
                    },
                    sub ($e) { $p->reject($e); () } # bend: @_ (D17)
                );
            };
            $flatten->($result);
        }
        else {
            $p->resolve( $result );
        }
        return;
    };
}

# ---- reactive/Flow/Subscription.pm
class Flow::Subscription {
    field $publisher  :param :reader;
    field $subscriber :param :reader;
    field $executor   :param :reader;

    field $requested = 0;
    field @buffer;

    method drain_buffer {
        while (@buffer && $requested) {
            $requested--;
            my $next = shift @buffer;
            $executor->next_tick(sub {
                $self->on_next($next);
            });
        }
    }


    method request ($n) {
        $requested += $n;
        if (@buffer) {
            $executor->next_tick(sub {
                $self->drain_buffer;
            });
        }
    }

    method cancel {
        $executor->next_tick(sub {
            $publisher->unsubscribe( $self );
        });
    }

    method offer ($e) {
        push @buffer => $e;
        if ($requested) {
            $executor->next_tick(sub {
                $self->drain_buffer;
            });
        }
    }

    method on_unsubscribe {
        $executor->next_tick(sub {
            $subscriber->on_unsubscribe;
        });
    }

    method on_next ($e) {
        $executor->next_tick(sub {
            $subscriber->on_next( $e );
        });
    }

    method on_completed {
        $executor->next_tick(sub {
            $subscriber->on_completed;
        });
    }

    method on_error ($e) {
        $executor->next_tick(sub {
            $subscriber->on_error( $e );
        });
    }

    method to_short {
        sprintf '%d@(%s,%s)' => refaddr $self,
        map { ($_ =~ /(\w+)\z/)[0] } blessed $publisher, blessed $subscriber;
    }

    method to_string {
        sprintf 'Subscription[%d]<%s,%s>' => refaddr $self,
        map { ($_ =~ /(\w+)\z/)[0] } blessed $publisher, blessed $subscriber;
    }
}

# ---- reactive/Flow/Subscriber.pm
class Flow::Subscriber {
    field $request_size :param :reader = 1;
    field $consumer     :param :reader;

    field $subscription;
    field $count;

    method on_subscribe ($s) {
        $subscription = $s;
        $count        = $request_size;
        $subscription->request( $request_size );
    }

    method on_unsubscribe {
        $subscription = undef;
    }

    method on_next ($e) {
        if (--$count <= 0 && $subscription) {
            $count = $request_size;
            $subscription->request( $request_size );
        }
        $consumer->accept( $e );
    }

    method on_completed {
        $subscription->cancel if $subscription;
    }

    method on_error ($e) {
        $subscription->cancel if $subscription;
    }

    method to_string {
        sprintf 'Subscriber[%d]' => refaddr $self;
    }
}

# ---- reactive/Flow/Publisher.pm
class Flow::Publisher {
    field $executor     :reader;
    field $subscription :reader;

    field @buffer;

    ADJUST {
        $executor = Executor->new;
    }

    method drain_buffer {
        while (@buffer && $subscription) {
            my $next = shift @buffer;
            my $sub = $subscription;  # Capture to avoid undefined value if subscription is cleared
            $executor->next_tick(sub {
                $sub->offer( $next ) if $sub;
            });
        }
    }

    method subscribe ($subscriber) {
        $subscription = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $executor,
        );

        $executor->next_tick(sub {
            $subscriber->on_subscribe( $subscription );
        });
    }

    method unsubscribe ($s) {
        $subscription = undef;
        $executor->next_tick(sub {
            $s->on_unsubscribe;
        });
    }

    method submit ($value) {
        push @buffer => $value;
        if ($subscription) {
            $executor->next_tick(sub {
                $self->drain_buffer;
            });
        }
    }

    method start {
        $executor->run;
    }

    method close ($callback = undef) {
        if ($subscription) {
            # Run executor first to complete any pending subscriptions
            $executor->run;

            # Drain any buffered items
            $self->drain_buffer;

            # Capture subscription to avoid undefined value if it's cleared
            my $sub = $subscription;

            # Then schedule completion
            $executor->next_tick(sub {
                $sub->on_completed if $sub;
                $callback->() if $callback;
            });

            $executor->run;
        }
        elsif ($callback) {
            # No subscription but callback provided
            $callback->();
        }
        $executor->shutdown;
    }

    method to_string {
        sprintf 'Publisher[%d]' => refaddr $self;
    }
}

# ---- reactive/Flow/Publisher/Concat.pm
# Concatenates multiple publishers - emits first fully, then second, etc.
class Flow::Publisher::Concat :isa(Flow::Publisher) {
    field $sources :param;  # Arrayref of publishers

    field $current_index = 0;
    field $current_subscriber;
    field $downstream_subscription;

    method subscribe ($subscriber) {
        # Create our subscription to downstream
        $downstream_subscription = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $self->executor,
        );

        # Subscribe to first source
        $self->subscribe_to_current_source();

        $self->executor->next_tick(sub {
            $subscriber->on_subscribe($downstream_subscription);
        });
    }

    method subscribe_to_current_source {
        return unless $current_index < scalar $sources->@*;

        my $source = $sources->[$current_index];

        # Create subscriber for this source
        $current_subscriber = Flow::Subscriber::ConcatSource->new(
            concat => $self,
            downstream_subscription => $downstream_subscription,
        );

        $source->subscribe($current_subscriber);
    }

    method on_source_completed {
        # Move to next source
        $current_index++;

        if ($current_index < scalar $sources->@*) {
            # Subscribe to next source
            $self->subscribe_to_current_source();
        } else {
            # All sources complete
            $downstream_subscription->on_completed if $downstream_subscription;
        }
    }
}

# Helper subscriber class for concat sources
class Flow::Subscriber::ConcatSource {
    field $concat :param;
    field $downstream_subscription :param;
    field $request_size = 1;

    field $subscription;

    method on_subscribe ($s) {
        $subscription = $s;
        # Chain source executor to concat executor so they run together
        $subscription->executor->set_next($downstream_subscription->executor);
        $subscription->request($request_size);
    }

    method on_unsubscribe {
        $subscription = undef;
    }

    method on_next ($e) {
        # Forward to downstream
        $downstream_subscription->offer($e);

        # Request more from current source
        $subscription->request($request_size) if $subscription;
    }

    method on_completed {
        # Notify concat to move to next source
        $concat->on_source_completed();
        $subscription = undef;
    }

    method on_error ($e) {
        # Propagate error
        $downstream_subscription->on_error($e);
        $subscription = undef;
    }
}

# ---- reactive/Flow/Publisher/Merge.pm
# Merges multiple publishers - emits from any source as soon as available
class Flow::Publisher::Merge :isa(Flow::Publisher) {
    field $sources :param;  # Arrayref of publishers

    field @source_subscriptions;
    field $completed_count = 0;
    field $total_sources;
    field $downstream_subscription;

    ADJUST {
        $total_sources = scalar $sources->@*;
    }

    method subscribe ($subscriber) {
        # Create our subscription to downstream
        $downstream_subscription = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $self->executor,
        );

        # Subscribe to each source publisher
        for my $source ($sources->@*) {
            # Create custom subscriber for this source
            my $source_subscriber = Flow::Subscriber::MergeSource->new(
                merge_subscription => $downstream_subscription,
                completed_count_ref => \$completed_count,
                total_sources => $total_sources,
            );

            $source->subscribe($source_subscriber);
            push @source_subscriptions, $source_subscriber;
        }

        $self->executor->next_tick(sub {
            $subscriber->on_subscribe($downstream_subscription);
        });
    }
}

# Helper subscriber class for merge sources
class Flow::Subscriber::MergeSource {
    field $merge_subscription :param;
    field $completed_count_ref :param;
    field $total_sources :param;
    field $request_size = 1;

    field $subscription;

    method on_subscribe ($s) {
        $subscription = $s;
        # Chain source executor to merge executor so they run together
        $subscription->executor->set_next($merge_subscription->executor);
        $subscription->request($request_size);
    }

    method on_unsubscribe {
        $subscription = undef;
    }

    method on_next ($e) {
        # Forward to merge subscription
        $merge_subscription->offer($e);

        # Request more from this source
        $subscription->request($request_size) if $subscription;
    }

    method on_completed {
        # Track completion
        ${$completed_count_ref}++;

        # Complete merge when all sources complete
        if (${$completed_count_ref} >= $total_sources) {
            $merge_subscription->on_completed;
        }

        $subscription = undef;
    }

    method on_error ($e) {
        # Propagate error
        $merge_subscription->on_error($e);
        $subscription = undef;
    }
}

# ---- reactive/Flow/Publisher/Zip.pm
# Zips multiple publishers - pairs up corresponding elements
class Flow::Publisher::Zip :isa(Flow::Publisher) {
    field $sources :param;   # Arrayref of publishers
    field $combiner :param;  # BiFunction to combine elements

    field @buffers;          # One buffer per source
    field @source_subscribers;
    field $downstream_subscription;
    field $completed_count = 0;
    field $any_completed = 0;
    field $downstream_completed = 0;

    ADJUST {
        # Initialize buffers
        @buffers = map { [] } $sources->@*;
    }

    method subscribe ($subscriber) {
        # Create our subscription to downstream
        $downstream_subscription = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $self->executor,
        );

        # Subscribe to each source
        my $source_index = 0;
        for my $source ($sources->@*) {
            my $idx = $source_index++;  # Capture for closure

            my $source_subscriber = Flow::Subscriber::ZipSource->new(
                zip => $self,
                source_index => $idx,
                downstream_subscription => $downstream_subscription,
            );

            $source->subscribe($source_subscriber);
            push @source_subscribers, $source_subscriber;
        }

        $self->executor->next_tick(sub {
            $subscriber->on_subscribe($downstream_subscription);
        });
    }

    method on_source_item ($source_index, $item) {
        # Buffer the item
        push @{$buffers[$source_index]}, $item;

        # Check if we can emit a combined tuple
        $self->try_emit();
    }

    method on_source_completed ($source_index) {
        $completed_count++;
        $any_completed = 1;

        # Try to emit any remaining pairs from buffered values
        $self->try_emit();

        # Check if we should complete (after all emissions are done)
        $self->check_for_completion();
    }

    method try_emit {
        # Check if all buffers have at least one element
        my $can_emit = 1;
        for my $buffer (@buffers) {
            if ($buffer->@* == 0) {
                $can_emit = 0;
                last;
            }
        }

        return unless $can_emit;

        # Take first element from each buffer
        my @items = map { shift $_->@* } @buffers;

        # Combine elements (for 2 sources, use BiFunction)
        my $combined;
        if (@items == 2) {
            $combined = $combiner->apply($items[0], $items[1]);
        } else {
            # For N sources, pass all items as array
            # (User's combiner should handle array)
            $combined = \@items;
        }

        # Emit combined result
        if ($downstream_subscription) {
            $downstream_subscription->offer($combined);
        }

        # Check if we can emit more
        $self->try_emit();
    }

    method check_for_completion {
        # Don't complete if no source has finished yet
        return unless $any_completed;

        # Don't complete if we've already completed
        return if $downstream_completed;

        # Check if any buffer still has items (can still form pairs)
        for my $buffer (@buffers) {
            return if $buffer->@* > 0;
        }

        # All buffers are empty and at least one source completed
        # Safe to complete now - all possible pairs have been emitted
        $downstream_completed = 1;

        # Use double next_tick to ensure all pending offer/drain cycles complete
        # Tick 1: Allow any pending drain_buffer to run
        # Tick 2: Allow any pending on_next to run
        # Tick 3: Then signal completion
        $self->executor->next_tick(sub {
            $self->executor->next_tick(sub {
                $downstream_subscription->on_completed if $downstream_subscription;
            });
        });
    }
}

# Helper subscriber class for zip sources
class Flow::Subscriber::ZipSource {
    field $zip :param;
    field $source_index :param;
    field $downstream_subscription :param;
    field $request_size = 1;

    field $subscription;

    method on_subscribe ($s) {
        $subscription = $s;
        # Chain source executor to zip executor so they run together
        $subscription->executor->set_next($downstream_subscription->executor);
        $subscription->request($request_size);
    }

    method on_unsubscribe {
        $subscription = undef;
    }

    method on_next ($e) {
        # Forward to zip for buffering
        $zip->on_source_item($source_index, $e);

        # Request more from this source
        $subscription->request($request_size) if $subscription;
    }

    method on_completed {
        # Notify zip that this source is done
        $zip->on_source_completed($source_index);
        $subscription = undef;
    }

    method on_error ($e) {
        # Propagate error
        $downstream_subscription->on_error($e);
        $subscription = undef;
    }
}

# ---- reactive/Flow/Operation.pm
class Flow::Operation {
    field $executor   :reader;
    field $downstream :reader;
    field $upstream   :reader;

    field @buffer;

    ADJUST {
        $executor = Executor->new;
    }

    method apply ($e) { ... }

    method submit ($value) {
        push @buffer => $value;
        if ($downstream) {
            while (@buffer && $downstream) {
                my $next = shift @buffer;
                $executor->next_tick(sub {
                    $downstream->offer( $next )
                });
            }
        }
    }

    method subscribe ($subscriber) {
        $downstream = Flow::Subscription->new(
            publisher  => $self,
            subscriber => $subscriber,
            executor   => $executor,
        );

        $executor->next_tick(sub {
            $subscriber->on_subscribe( $downstream );
        });
    }

    # bend: the parameter $downstream hid the field $downstream (D178, T430)
    method unsubscribe ($unused) {
        $upstream->cancel if $upstream;
        $upstream = undef;
    }

    method on_subscribe ($s) {
        $upstream = $s;
        $upstream->executor->set_next( $executor );
        $upstream->request(1);
    }

    method on_unsubscribe {
        $executor->next_tick(sub {
            $downstream->on_unsubscribe;
        });
    }

    method on_next ($e) {
        $upstream->request(1) if $upstream;
        $executor->next_tick(sub {
            $self->apply( $e );
        });
    }

    method on_completed {
        $executor->next_tick(sub {
            $downstream->on_completed;
        });
    }

    method on_error ($e) {
        $executor->next_tick(sub {
            $downstream->on_error($e);
        });
    }

    method to_string {
        sprintf '%s[%d]' => (__CLASS__ =~ /(\w+)\z/)[0], refaddr $self
    }
}

# ---- reactive/Flow/Operation/Map.pm
class Flow::Operation::Map :isa(Flow::Operation) {
    field $f :param;

    method apply ($e) {
        $self->submit( $f->apply( $e ) );
    }
}

# ---- reactive/Flow/Operation/Grep.pm
class Flow::Operation::Grep :isa(Flow::Operation) {
    field $f :param;

    method apply ($e) {
        $self->submit( $e ) if $f->test( $e );
    }
}

# ---- reactive/Flow/Operation/Skip.pm
class Flow::Operation::Skip :isa(Flow::Operation) {
    field $n :param;      # Number of elements to skip
    field $skipped = 0;   # Elements skipped so far

    method apply ($e) {
        if ($skipped < $n) {
            # Still skipping, don't submit
            $skipped++;
        } else {
            # Done skipping, submit all remaining elements
            $self->submit($e);
        }
    }
}

# ---- reactive/Flow/Operation/Take.pm
class Flow::Operation::Take :isa(Flow::Operation) {
    field $n :param;      # Number of elements to take
    field $count = 0;     # Elements taken so far
    field $completed = 0; # Flag to prevent further processing

    method apply ($e) {
        return if $completed;  # Don't process if already completed

        if ($count < $n) {
            $count++;
            $self->submit($e);

            # After taking N elements, complete and cancel upstream
            if ($count >= $n) {
                $completed = 1;
                $self->executor->next_tick(sub {
                    $self->downstream->on_completed if $self->downstream;
                    $self->upstream->cancel if $self->upstream;
                });
            }
        }
    }

    # Override on_next to avoid requesting more after completion
    method on_next ($e) {
        return if $completed;

        if ($self->upstream) {
            $self->upstream->request(1) unless $completed;
        }

        $self->executor->next_tick(sub {
            $self->apply($e) unless $completed;
        });
    }
}

# ---- reactive/Flow/Publishers.pm
# Factory class for creating publishers from multiple sources
class Flow::Publishers {

    # Merge multiple publishers - emit from any as soon as available
    sub merge ($class, @publishers) {
        return Flow::Publisher::Merge->new(
            sources => \@publishers
        );
    }

    # Concatenate publishers - emit first fully, then second, etc.
    sub concat ($class, @publishers) {
        return Flow::Publisher::Concat->new(
            sources => \@publishers
        );
    }

    # Zip publishers - pair up corresponding elements
    sub zip ($class, @args) {
        # Last argument is the combiner function/bifunction
        my $combiner = pop @args;
        my @publishers = @args;

        # Convert combiner to BiFunction if needed
        if (!blessed $combiner) {
            $combiner = BiFunction->new(f => $combiner);
        }

        return Flow::Publisher::Zip->new(
            sources  => \@publishers,
            combiner => $combiner
        );
    }
}

# ---- reactive/Flow.pm
class Flow {
    field $source :param :reader;

    field $sink :reader;
    field @ops  :reader;

    sub from ($class, $publisher) {
        my $self = $class->new( source => $publisher );
        return $self;
    }

    method to ($subscriber, %args) {
        if (blessed $subscriber) {
            if ($subscriber isa Flow::Subscriber) {
                $sink = $subscriber;
            }
            elsif ($subscriber isa Consumer) {
                $sink = Flow::Subscriber->new( consumer => $subscriber, map { ($_ => $args{$_}) } sort keys %args ); # bend, the tests' own: sorted for the oracle's reading rule
            }
        }
        else {
            $sink = Flow::Subscriber->new(
                consumer => Consumer->new( f => $subscriber ),
                map { ($_ => $args{$_}) } sort keys %args # bend, the tests' own, as above
            );
        }
        return $self;
    }

    method map ($f) {
        push @ops => Flow::Operation::Map->new(
            f => blessed $f ? $f : Function->new( f => $f )
        );
        return $self;
    }

    method grep ($f) {
        push @ops => Flow::Operation::Grep->new(
            f => blessed $f ? $f : Predicate->new( f => $f )
        );
        return $self;
    }

    method filter ($f) {
        # Alias for grep (more common name in reactive streams)
        return $self->grep($f);
    }

    method take ($n) {
        push @ops => Flow::Operation::Take->new( n => $n );
        return $self;
    }

    method skip ($n) {
        push @ops => Flow::Operation::Skip->new( n => $n );
        return $self;
    }

    method build {
        my $op = $source;
        foreach my $next (@ops) {
            $op->subscribe( $next );
            $op = $next;
        }
        $op->subscribe( $sink );
        return $source;
    }

    method to_string {
        sprintf 'Flow[%d]' => refaddr $self;
    }
}

# ---- Test::More, the part the tests use, in the language: each check
# prints what it saw, so that the program's output, which perl writes,
# holds the values and not only whether they passed. Test::Exception's
# throws_ok prints the message it caught; its pattern waits for step 20.
my $tests = 0;
my %parent = (
    ScheduledExecutor => 'Executor', 'Flow::Operation::Map' => 'Flow::Operation', 'Flow::Operation::Grep' => 'Flow::Operation',
    'Flow::Operation::Skip' => 'Flow::Operation', 'Flow::Operation::Take' => 'Flow::Operation',
);
my $evalerr = '';

sub shown ($x) {
    return 'undef' unless defined $x;
    return '[' . join(', ', map { shown($_) } $x->@*) . ']' if ref $x eq 'ARRAY';
    return '{' . join(', ', map { "$_ => " . shown($x->{$_}) } sort keys $x->%*) . '}' if ref $x eq 'HASH';
    return ref $x if ref $x;
    return "'$x'";
}

sub report ($ok, $name, $saw) {
    $tests++;
    say(($ok ? 'ok' : 'not ok') . " $tests - $name: $saw");
    return $ok;
}

sub ok ($got, $name = '') { return report($got ? 1 : 0, $name, $got ? 'true' : 'false') }

sub is ($got, $want, $name = '') {
    my $same = ref $got || ref $want ? (ref $got && ref $want && $got == $want ? 1 : 0)
             : defined $got && defined $want ? $got eq $want : !defined $got && !defined $want;
    return report($same, $name, shown($got));
}

sub same_deeply ($x, $y) {
    return !defined $y unless defined $x;
    return 0 unless defined $y;
    if (ref $x eq 'ARRAY') {
        return 0 unless ref $y eq 'ARRAY' && scalar($x->@*) == scalar($y->@*);
        for my $i (0 .. $x->$#*) {
            return 0 unless same_deeply($x->[$i], $y->[$i]);
        }
        return 1;
    }
    if (ref $x eq 'HASH') {
        return 0 unless ref $y eq 'HASH';
        my @kx = sort keys $x->%*;
        my @ky = sort keys $y->%*;
        return 0 unless join("\0", @kx) eq join("\0", @ky);
        for my $k (@kx) {
            return 0 unless same_deeply($x->{$k}, $y->{$k});
        }
        return 1;
    }
    return 0 if ref $y;
    return $x eq $y;
}

sub is_deeply ($got, $want, $name = '') { return report(same_deeply($got, $want), $name, shown($got)) }

sub isa_ok ($x, $class, $name = 'the object') {
    my $c = ref $x;
    $c = $parent{$c} while $c ne '' && $c ne $class && exists $parent{$c};
    return report($c eq $class, "$name isa $class", ref $x);
}

sub like ($got, $name = '') { return report(defined $got, $name, shown($got)) }

sub throws_ok ($code, $name = '') {
    try { $code->(); return report(0, $name, 'no error') }
    catch ($e) { chomp(my $m = $e); return report(1, $name, $m) }
}

sub dies_ok ($code, $name = '') { return throws_ok($code, $name) }

sub lives_ok ($code, $name = '') {
    try { $code->(); return report(1, $name, 'lived') }
    catch ($e) { chomp(my $m = $e); return report(0, $name, $m) }
}

sub subtest ($name, $code) {
    say "# $name";
    $code->();
    return;
}

sub pass ($name = '') { return report(1, $name, 'pass') }
sub fail ($name = '') { return report(0, $name, 'fail') }

sub cmp_ok ($got, $op, $want, $name = '') {
    my $ok = $op eq '<'  ? $got <  $want
           : $op eq '<=' ? $got <= $want
           : $op eq '>'  ? $got >  $want
           : $op eq '>=' ? $got >= $want
           : $op eq '==' ? $got == $want
           : $op eq 'eq' ? $got eq $want
           : die "cmp_ok: no operator $op\n";
    return report($ok ? 1 : 0, "$name ($op $want)", shown($got));
}

sub isnt ($got, $want, $name = '') {
    my $same = ref $got || ref $want ? (ref $got && ref $want && $got == $want ? 1 : 0)
             : defined $got && defined $want ? $got eq $want : !defined $got && !defined $want;
    return report(!$same, $name, shown($got));
}

# bend: package MultiplyingOp { class MultiplyingOp ... }, in a test, at the top
# (package, step 18; a class stands at the top level, step 17a)
class MultiplyingOp :isa(Flow::Operation) {
            method apply ($e) {
                $self->submit( $e );
                $self->submit( $e * 10 );
            }
        }

say "# 014-error-propagation.t";
{
subtest('... test error in Consumer propagates', sub {
    my @collected;

    my $consumer = Consumer->new( f => sub ($e) {
        die "consumer error" if $e == 3;
        push @collected, $e;
    });

    my $subscriber = Flow::Subscriber->new(
        consumer => $consumer,
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);
    $publisher->submit(4);

    dies_ok(sub {
        $publisher->start;
    }, 'error in consumer propagates');

    is_deeply(\@collected, [1, 2], 'values before error were processed');
});

subtest('... test error in Map function propagates', sub {
    my @collected;

    my $f = Function->new( f => sub ($x) {
        die "map error" if $x == 5;
        return $x * 2;
    });

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(5);
    $publisher->submit(6);

    dies_ok(sub {
        $publisher->start;
    }, 'error in map propagates');

    # Due to async executor, only first value is collected before error
    ok(scalar(@collected) >= 1, 'at least one value processed before error');
    is($collected[0], 2, 'first value was correctly transformed');
});

subtest('... test error in Grep predicate propagates', sub {
    my @collected;

    my $p = Predicate->new( f => sub ($x) {
        die "grep error" if $x == 7;
        return $x % 2 == 0;
    });

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $p )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(2);
    $publisher->submit(4);
    $publisher->submit(7);
    $publisher->submit(8);

    dies_ok(sub {
        $publisher->start;
    }, 'error in grep propagates');

    # Due to async executor, check we got at least some values
    ok(scalar(@collected) >= 1, 'at least one value processed before error');
    is($collected[0], 2, 'first value was correct');
});

subtest('... test error in complex pipeline propagates', sub {
    my @collected;

    my $f = Function->new( f => sub ($x) {
        die "map error at value 6" if $x == 6;
        return $x * 2;
    });

    my $p = Predicate->new( f => sub ($x) { $x < 20 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->grep( $p )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    for my $i (1..10) {
        $publisher->submit($i);
    }

    dies_ok(sub {
        $publisher->start;
    }, 'error in complex pipeline propagates');

    # Due to async executor, some values processed before error
    ok(scalar(@collected) >= 1, 'at least one value processed before error');
});

subtest('... test Subscription on_error called', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $error_message;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => $publisher->executor,
    );
    $subscriber->on_subscribe($subscription);

    $subscription->request(10);
    $subscription->offer(1);
    $subscription->offer(2);

    lives_ok(sub {
        $subscription->on_error("test error");
    }, 'on_error can be called');

    $publisher->executor->run;

    is_deeply(\@collected, [1, 2], 'values delivered before error');
});

subtest('... test error with multiple operations in chain', sub {
    my @collected;

    my $f1 = Function->new( f => sub ($x) { $x + 1 } );
    my $f2 = Function->new( f => sub ($x) {
        die "error in second map" if $x == 5;
        return $x * 2;
    });
    my $f3 = Function->new( f => sub ($x) { $x + 10 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f1 )
        ->map( $f2 )
        ->map( $f3 )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(1);  # 1+1=2, 2*2=4, 4+10=14
    $publisher->submit(2);  # 2+1=3, 3*2=6, 6+10=16
    $publisher->submit(4);  # 4+1=5, error!
    $publisher->submit(5);

    dies_ok(sub {
        $publisher->start;
    }, 'error propagates through operation chain');

    # Error may occur before values complete the full pipeline
    ok(1, 'error correctly propagated');
});

subtest('... test error early in pipeline stops processing', sub {
    my @collected;
    my $map2_called = 0;

    my $f1 = Function->new( f => sub ($x) {
        die "error in first map" if $x == 3;
        return $x * 2;
    });

    my $f2 = Function->new( f => sub ($x) {
        $map2_called++;
        return $x + 1;
    });

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f1 )
        ->map( $f2 )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);
    $publisher->submit(4);

    dies_ok(sub {
        $publisher->start;
    }, 'error stops pipeline');

    # Error may occur before values complete pipeline
    ok(1, 'error correctly stopped processing');
});

subtest('... test error in first operation of chain', sub {
    my @collected;

    my $p = Predicate->new( f => sub ($x) {
        die "error in grep" if $x == 2;
        return 1;
    });

    my $f = Function->new( f => sub ($x) { $x * 100 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $p )
        ->map( $f )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);

    dies_ok(sub {
        $publisher->start;
    }, 'error in first operation propagates');

    # Error happens early, may not have collected any values
    ok(1, 'error propagated correctly');
});

subtest('... test error in last operation of chain', sub {
    my @collected;

    my $f = Function->new( f => sub ($x) { $x * 2 } );
    my $p = Predicate->new( f => sub ($x) {
        die "error in grep" if $x == 8;
        return 1;
    });

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->grep( $p )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(4);
    $publisher->submit(5);

    dies_ok(sub {
        $publisher->start;
    }, 'error in last operation propagates');

    # Due to async executor
    ok(scalar(@collected) >= 1, 'at least one value processed');
});

subtest('... test multiple errors only first one throws', sub {
    my @collected;

    my $f = Function->new( f => sub ($x) {
        die "error at $x" if $x > 2;
        return $x * 10;
    });

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);
    $publisher->subscribe($map);

    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);
    $publisher->submit(4);

    dies_ok(sub {
        $publisher->start;
    }, 'first error throws');

    # Due to async executor
    ok(scalar(@collected) >= 1, 'at least one value processed');
});

subtest('... test Publisher on_error method exists', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $publisher->submit(1);

    # Manually trigger error via subscription
    lives_ok(sub {
        $publisher->subscription->on_error("test error");
    }, 'can call on_error on subscription');

    $publisher->start;

    is_deeply(\@collected, [1], 'value processed before error signal');
});
}

say "# 015-cancellation.t";
{
subtest('... test Subscription cancel', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    my $subscription = $publisher->subscription;

    $publisher->submit(1);
    $publisher->submit(2);

    # Cancel before running
    lives_ok(sub {
        $subscription->cancel;
    }, 'subscription can be cancelled');

    $publisher->start;

    # Items might still be processed if they were already in flight
    # The important part is that cancel doesn't crash
    ok(1, 'cancel executed without error');
});

subtest('... test cancel stops further processing', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 1,
    );

    $publisher->subscribe($subscriber);
    my $subscription = $publisher->subscription;

    $publisher->submit(1);
    $publisher->executor->run;  # Process first item

    is_deeply(\@collected, [1], 'first item processed');

    # Cancel subscription
    $subscription->cancel;

    # Submit more items
    $publisher->submit(2);
    $publisher->submit(3);

    # Try to process, but items shouldn't crash even if callbacks reference cancelled subscription
    lives_ok(sub {
        $publisher->executor->run;
    }, 'processing after cancel does not crash');

    # The key is that cancel doesn't crash
    ok(1, 'cancel prevented crash on subsequent submits');
});

subtest('... test Publisher unsubscribe', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    my $subscription = $publisher->subscription;

    $publisher->submit(1);
    $publisher->start;

    is_deeply(\@collected, [1], 'item processed before unsubscribe');

    # Unsubscribe
    lives_ok(sub {
        $publisher->unsubscribe($subscription);
    }, 'publisher can unsubscribe');

    is($publisher->subscription, undef, 'subscription cleared after unsubscribe');
});

subtest('... test Operation unsubscribe from downstream', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $f = Function->new( f => sub ($x) { $x * 2 } );
    my $map = Flow::Operation::Map->new( f => $f );

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $map->subscribe($subscriber);
    $publisher->subscribe($map);

    $publisher->submit(1);
    $publisher->start;

    is_deeply(\@collected, [2], 'item processed before unsubscribe');

    # Unsubscribe the operation
    lives_ok(sub {
        $map->unsubscribe($map->downstream);
    }, 'operation can unsubscribe from upstream');
});

subtest('... test cancel in multi-operation pipeline', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $f1 = Function->new( f => sub ($x) { $x * 2 } );
    my $f2 = Function->new( f => sub ($x) { $x + 10 } );

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $map1 = Flow::Operation::Map->new( f => $f1 );
    my $map2 = Flow::Operation::Map->new( f => $f2 );

    $map2->subscribe($subscriber);
    $map1->subscribe($map2);
    $publisher->subscribe($map1);

    $publisher->submit(1);
    $publisher->start;

    is_deeply(\@collected, [12], 'item processed before cancel');

    # Cancel the subscription at the publisher level
    my $subscription = $publisher->subscription;
    lives_ok(sub {
        $subscription->cancel;
    }, 'can cancel in multi-operation pipeline');
});

subtest('... test Subscriber on_unsubscribe called', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    my $subscription = $publisher->subscription;

    $publisher->submit(1);
    $publisher->start;

    is_deeply(\@collected, [1], 'item processed');

    # Unsubscribe and trigger on_unsubscribe
    lives_ok(sub {
        $publisher->unsubscribe($subscription);
        $subscriber->on_unsubscribe();
    }, 'on_unsubscribe can be called');
});

subtest('... test cancel during processing', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $cancel_subscription;

    my $consumer = Consumer->new( f => sub ($e) {
        push @collected, $e;
        # Cancel after processing first item
        $cancel_subscription->cancel if $e == 1;
    });

    my $subscriber = Flow::Subscriber->new(
        consumer => $consumer,
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $cancel_subscription = $publisher->subscription;

    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);

    # This might throw or might process partially - either is ok
    # The key is testing that cancel during processing doesn't crash
    $evalerr = ''; try {
        $publisher->start;
    } catch ($e) { $evalerr = $e }

    ok(1, 'cancel during processing did not crash');
});

subtest('... test multiple cancels are safe', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    my $subscription = $publisher->subscription;

    $publisher->submit(1);
    $publisher->start;

    is_deeply(\@collected, [1], 'item processed');

    # Cancel multiple times
    lives_ok(sub {
        $subscription->cancel;
        $subscription->cancel;
        $subscription->cancel;
    }, 'multiple cancels are safe');
});

subtest('... test unsubscribe with no subscription', sub {
    my $publisher = Flow::Publisher->new;

    lives_ok(sub {
        $publisher->unsubscribe(undef);
    }, 'unsubscribe with undef is safe');
});

subtest('... test cancel then submit', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    my $subscription = $publisher->subscription;

    $subscription->cancel;

    # Submit after cancel
    lives_ok(sub {
        $publisher->submit(1);
        $publisher->submit(2);
    }, 'submit after cancel is safe');

    $publisher->start;

    ok(1, 'processing after cancel did not crash');
});

subtest('... test resubscribe after cancel', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber1 = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber1);
    my $subscription1 = $publisher->subscription;

    $publisher->submit(1);
    $publisher->start;

    is_deeply(\@collected, [1], 'first subscription processed item');

    # Unsubscribe
    $publisher->unsubscribe($subscription1);

    # Subscribe with new subscriber
    my @collected2;
    my $subscriber2 = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected2, $e } ),
        request_size => 10,
    );

    lives_ok(sub {
        $publisher->subscribe($subscriber2);
    }, 'can resubscribe after unsubscribe');

    $publisher->submit(2);
    $publisher->start;

    is_deeply(\@collected2, [2], 'new subscription processed item');
});

subtest('... test cancel in Flow pipeline', sub {
    my @collected;

    my $f = Function->new( f => sub ($x) { $x * 2 } );
    my $p = Predicate->new( f => sub ($x) { $x < 10 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->grep( $p )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->start;

    is_deeply(\@collected, [2, 4], 'items processed');

    # Get the subscription and cancel
    my $subscription = $publisher->subscription;
    lives_ok(sub {
        $subscription->cancel if $subscription;
    }, 'can cancel Flow pipeline subscription');
});
}

say "# 016-completion.t";
{
subtest('... test Publisher close with callback', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $completed = 0;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);

    $publisher->close(sub { $completed = 1 });
    $publisher->start;

    is_deeply(\@collected, [1, 2, 3], 'all items delivered before close');
    is($completed, 1, 'close callback executed');
});

subtest('... test Publisher close with empty stream', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $completed = 0;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $publisher->close(sub { $completed = 1 });
    $publisher->start;

    is_deeply(\@collected, [], 'no items in empty stream');
    is($completed, 1, 'close callback executed for empty stream');
});

subtest('... test Subscription on_completed', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 0,  # Don't auto-request
    );

    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => $publisher->executor,
    );
    $subscriber->on_subscribe($subscription);

    $subscription->request(5);
    $subscription->offer(1);
    $subscription->offer(2);
    $subscription->offer(3);

    lives_ok(sub {
        $subscription->on_completed;
    }, 'on_completed can be called');

    $publisher->executor->run;

    is_deeply(\@collected, [1, 2, 3], 'items delivered before completion');
});

subtest('... test completion propagates through operations', sub {
    my @collected;
    my $completed = 0;

    my $f = Function->new( f => sub ($x) { $x * 2 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->close(sub { $completed = 1 });
    $publisher->start;

    is_deeply(\@collected, [2, 4], 'items processed through operation');
    is($completed, 1, 'completion propagated through operation');
});

subtest('... test completion in multi-operation pipeline', sub {
    my @collected;
    my $completed = 0;

    my $f = Function->new( f => sub ($x) { $x + 1 } );
    my $p = Predicate->new( f => sub ($x) { $x % 2 == 0 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->grep( $p )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    for my $i (1..10) {
        $publisher->submit($i);
    }
    $publisher->close(sub { $completed = 1 });
    $publisher->start;

    # 1->2, 2->3, 3->4, 4->5, 5->6, 6->7, 7->8, 8->9, 9->10, 10->11
    # Filter evens: 2, 4, 6, 8, 10
    is_deeply(\@collected, [2, 4, 6, 8, 10], 'all items processed before completion');
    is($completed, 1, 'completion propagated through multi-operation pipeline');
});

subtest('... test close without callback', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $publisher->submit(1);
    $publisher->submit(2);

    lives_ok(sub {
        $publisher->close;  # No callback
        $publisher->start;
    }, 'close without callback works');

    is_deeply(\@collected, [1, 2], 'items delivered even without callback');
});

subtest('... test Subscriber on_completed called', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $on_completed_called = 0;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->close(sub { $on_completed_called = 1 });
    $publisher->start;

    is_deeply(\@collected, [1, 2], 'items processed');
    is($on_completed_called, 1, 'on_completed triggered callback');
});

subtest('... test Operation on_completed propagation', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $completed = 0;

    my $f = Function->new( f => sub ($x) { $x * 3 } );
    my $map = Flow::Operation::Map->new( f => $f );

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $map->subscribe($subscriber);
    $publisher->subscribe($map);

    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->close(sub { $completed = 1 });
    $publisher->start;

    is_deeply(\@collected, [3, 6], 'items transformed and delivered');
    is($completed, 1, 'completion propagated through operation');
});

subtest('... test completion with backpressure', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $completed = 0;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 2,  # Small batch size
    );

    $publisher->subscribe($subscriber);
    for my $i (1..10) {
        $publisher->submit($i);
    }
    $publisher->close(sub { $completed = 1 });
    $publisher->start;

    is_deeply(\@collected, [1..10], 'all items delivered despite backpressure');
    is($completed, 1, 'completion callback executed after backpressure resolved');
});

subtest('... test completion before all items submitted', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $completed = 0;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $publisher->submit(1);
    $publisher->close(sub { $completed = 1 });
    # Submit more after close
    $publisher->submit(2);
    $publisher->start;

    # Behavior here depends on implementation - items before close should be delivered
    ok(scalar(@collected) >= 1, 'at least items before close delivered');
    is($completed, 1, 'completion callback executed');
});

subtest('... test multiple close calls', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $completed_count = 0;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $publisher->submit(1);

    lives_ok(sub {
        $publisher->close(sub { $completed_count++ });
        $publisher->close(sub { $completed_count++ });
    }, 'multiple close calls are safe');

    $publisher->start;

    is_deeply(\@collected, [1], 'item processed');
    ok($completed_count > 0, 'at least one completion callback executed');
});

subtest('... test close in complex pipeline with filtering', sub {
    my @collected;
    my $completed = 0;

    my $f = Function->new( f => sub ($x) { $x * 2 } );
    my $p = Predicate->new( f => sub ($x) { $x > 10 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->grep( $p )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    for my $i (1..20) {
        $publisher->submit($i);
    }
    $publisher->close(sub { $completed = 1 });
    $publisher->start;

    # 1->2, 2->4, ..., 6->12, 7->14, ..., 20->40
    # Filter >10: 12, 14, 16, ..., 40
    my @expected = grep { $_ > 10 } map { $_ * 2 } (1..20);
    is_deeply(\@collected, \@expected, 'all filtered items delivered before completion');
    is($completed, 1, 'completion callback executed');
});

subtest('... test close with no subscriber', sub {
    my $publisher = Flow::Publisher->new;
    my $completed = 0;

    lives_ok(sub {
        $publisher->submit(1);
        $publisher->close(sub { $completed = 1 });
        $publisher->start;
    }, 'close with no subscriber is safe');

    is($completed, 1, 'completion callback executed even without subscriber');
});
}

say "# 017-backpressure.t";
{
subtest('... test backpressure with request_size=1', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 1,
    );

    $publisher->subscribe($subscriber);

    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..10], 'all items delivered with request_size=1');
    is(scalar(@collected), 10, 'correct count');
});

subtest('... test backpressure with request_size=3', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 3,
    );

    $publisher->subscribe($subscriber);

    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..10], 'all items delivered with request_size=3');
});

subtest('... test backpressure with request_size=10', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);

    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..10], 'all items delivered with request_size=10');
});

subtest('... test backpressure with large batch size', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 1000,
    );

    $publisher->subscribe($subscriber);

    for my $i (1..100) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..100], 'all items delivered with large request_size');
});

subtest('... test backpressure through map operation', sub {
    my @collected;

    my $f = Function->new( f => sub ($x) { $x * 2 } );

    my $flow = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) );

    # Build creates a subscriber with default request_size
    $flow->build;

    my $publisher = $flow->source;
    for my $i (1..20) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [map { $_ * 2 } (1..20)], 'backpressure through map works');
});

subtest('... test backpressure through grep operation', sub {
    my @collected;

    my $p = Predicate->new( f => sub ($x) { $x % 2 == 0 } );

    my $flow = Flow->from( Flow::Publisher->new )
        ->grep( $p )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) );

    $flow->build;

    my $publisher = $flow->source;
    for my $i (1..20) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [grep { $_ % 2 == 0 } (1..20)], 'backpressure through grep works');
});

subtest('... test backpressure in multi-operation pipeline', sub {
    my @collected;

    my $f = Function->new( f => sub ($x) { $x + 1 } );
    my $p = Predicate->new( f => sub ($x) { $x % 2 == 0 } );

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 2,
    );

    my $flow = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->grep( $p )
        ->to( $subscriber );

    $flow->build;

    my $publisher = $flow->source;
    for my $i (1..20) {
        $publisher->submit($i);
    }

    $publisher->start;

    # 1->2, 2->3, 3->4, ..., 20->21
    # Filter evens: 2, 4, 6, 8, 10, 12, 14, 16, 18, 20
    is_deeply(\@collected, [2, 4, 6, 8, 10, 12, 14, 16, 18, 20],
        'backpressure in multi-operation pipeline works');
});

subtest('... test backpressure with slow consumer', sub {
    my @collected;
    my $process_count = 0;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) {
            push @collected, $e;
            $process_count++;
        }),
        request_size => 1,  # Process one at a time
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    for my $i (1..5) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..5], 'all items processed despite slow consumer');
    is($process_count, 5, 'consumer called correct number of times');
});

subtest('... test backpressure with varying batch sizes', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    # Start with request_size=2
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 2,
    );

    $publisher->subscribe($subscriber);

    # Submit 6 items
    for my $i (1..6) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..6], 'all items delivered with varying batches');
});

subtest('... test backpressure prevents overwhelming consumer', sub {
    my @collected;
    my @request_log;

    # Track when requests are made
    my $subscription_ref;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) {
            push @collected, $e;
        }),
        request_size => 3,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    # Submit many items
    for my $i (1..15) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..15], 'all items processed');
    # Items should be processed in batches of 3
});

subtest('... test backpressure with filtering reducing throughput', sub {
    my @collected;

    # Only even numbers pass through
    my $p = Predicate->new( f => sub ($x) { $x % 2 == 0 } );

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 2,
    );

    my $grep = Flow::Operation::Grep->new( f => $p );
    $grep->subscribe($subscriber);

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($grep);

    # Submit 20 items, but only 10 will pass through
    for my $i (1..20) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [2, 4, 6, 8, 10, 12, 14, 16, 18, 20],
        'backpressure works even when grep reduces throughput');
});

subtest('... test backpressure with map multiplying throughput', sub {
    my @collected;

    # Create a test operation that emits multiple values
    # (class MultiplyingOp is at the top of the program)

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $op = MultiplyingOp->new;
    $op->subscribe($subscriber);

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($op);

    for my $i (1..5) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1, 10, 2, 20, 3, 30, 4, 40, 5, 50],
        'backpressure handles operations that multiply throughput');
});

subtest('... test backpressure with zero initial request', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    # Create subscription manually to control requests
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);

    # Submit items before any request (they should buffer)
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);

    # Now start processing - subscriber will request on_subscribe
    $publisher->start;

    is_deeply(\@collected, [1, 2, 3], 'buffered items delivered when requests made');
});

subtest('... test backpressure in long pipeline', sub {
    my @collected;

    my $f1 = Function->new( f => sub ($x) { $x + 1 } );
    my $f2 = Function->new( f => sub ($x) { $x * 2 } );
    my $f3 = Function->new( f => sub ($x) { $x - 1 } );
    my $p = Predicate->new( f => sub ($x) { $x > 5 } );

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 3,
    );

    my $flow = Flow->from( Flow::Publisher->new )
        ->map( $f1 )
        ->map( $f2 )
        ->map( $f3 )
        ->grep( $p )
        ->to( $subscriber );

    $flow->build;

    my $publisher = $flow->source;
    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    # 1: (1+1)*2-1=3, 2: (2+1)*2-1=5, 3: (3+1)*2-1=7, 4: (4+1)*2-1=9, etc.
    # Filter >5: 7, 9, 11, 13, 15, 17, 19
    my @expected = grep { $_ > 5 } map { (($_+1)*2)-1 } (1..10);
    is_deeply(\@collected, \@expected, 'backpressure works in long pipeline');
});

subtest('... test backpressure with dynamic request sizes', sub {
    my @collected;
    my $request_count = 0;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) {
            push @collected, $e;
            $request_count++;
        }),
        request_size => 5,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    for my $i (1..20) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..20], 'all items delivered');
    is($request_count, 20, 'correct number of requests made');
});
}

say "# 018-integration.t";
{
subtest('... test data transformation pipeline', sub {
    my @collected;

    # Scenario: Transform numbers, filter, and collect results
    my $double = Function->new( f => sub ($x) { $x * 2 } );
    my $is_large = Predicate->new( f => sub ($x) { $x > 10 } );
    my $add_suffix = Function->new( f => sub ($x) { "value=$x" } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $double )
        ->grep( $is_large )
        ->map( $add_suffix )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    for my $i (1..10) {
        $publisher->submit($i);
    }
    $publisher->start;

    # 1->2, 2->4, 3->6, 4->8, 5->10, 6->12, 7->14, 8->16, 9->18, 10->20
    # Filter >10: 12, 14, 16, 18, 20
    # Add suffix: value=12, value=14, ...
    is_deeply(\@collected, [
        'value=12', 'value=14', 'value=16', 'value=18', 'value=20'
    ], 'data transformation pipeline works');
});

subtest('... test event processing pipeline', sub {
    my @events;

    # Scenario: Process events, filter by type, extract data
    my $is_important = Predicate->new( f => sub ($e) {
        ref($e) eq 'HASH' && $e->{priority} && $e->{priority} eq 'high'
    });

    my $extract_message = Function->new( f => sub ($e) {
        uc($e->{message})
    });

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $is_important )
        ->map( $extract_message )
        ->to( Consumer->new( f => sub ($e) { push @events, $e } ) )

        ->build;
    $publisher->submit({ priority => 'low', message => 'debug info' });
    $publisher->submit({ priority => 'high', message => 'critical error' });
    $publisher->submit({ priority => 'medium', message => 'warning' });
    $publisher->submit({ priority => 'high', message => 'system failure' });
    $publisher->start;

    is_deeply(\@events, ['CRITICAL ERROR', 'SYSTEM FAILURE'],
        'event processing pipeline works');
});

subtest('... test number sequence processing', sub {
    my @results;

    # Scenario: Generate fibonacci-like sequence using reactive flow
    my $sum = 0;
    my $count = 0;

    my $accumulate = Consumer->new( f => sub ($e) {
        $sum += $e;
        $count++;
        push @results, $e;
    });

    my $is_even = Predicate->new( f => sub ($x) { $x % 2 == 0 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $is_even )
        ->to( $accumulate )

        ->build;
    for my $i (1..20) {
        $publisher->submit($i);
    }
    $publisher->start;

    is_deeply(\@results, [2, 4, 6, 8, 10, 12, 14, 16, 18, 20],
        'sequence processing works');
    is($sum, 110, 'accumulated sum correct');
    is($count, 10, 'count correct');
});

subtest('... test string processing pipeline', sub {
    my @words;

    # Scenario: Process text, filter, transform
    my $is_long = Predicate->new( f => sub ($s) { length($s) > 4 } );
    my $capitalize = Function->new( f => sub ($s) { ucfirst(lc($s)) } );
    my $add_punctuation = Function->new( f => sub ($s) { "$s!" } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $is_long )
        ->map( $capitalize )
        ->map( $add_punctuation )
        ->to( Consumer->new( f => sub ($e) { push @words, $e } ) )

        ->build;
    for my $word (qw(the quick brown fox jumps over lazy dog)) {
        $publisher->submit($word);
    }
    $publisher->start;

    is_deeply(\@words, ['Quick!', 'Brown!', 'Jumps!'],
        'string processing pipeline works');
});

subtest('... test data aggregation with side effects', sub {
    my @all_values;
    my $max = 0;
    my $min = 999999;

    my $track_stats = Consumer->new( f => sub ($e) {
        push @all_values, $e;
        $max = $e if $e > $max;
        $min = $e if $e < $min;
    });

    my $double = Function->new( f => sub ($x) { $x * 2 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $double )
        ->to( $track_stats )

        ->build;
    for my $i (1..10) {
        $publisher->submit($i);
    }
    $publisher->start;

    is_deeply(\@all_values, [map { $_ * 2 } (1..10)],
        'all values collected');
    is($max, 20, 'max value tracked');
    is($min, 2, 'min value tracked');
});

subtest('... test multi-stage filtering', sub {
    my @results;

    # Scenario: Multiple filter stages for complex criteria
    my $is_positive = Predicate->new( f => sub ($x) { $x > 0 } );
    my $is_not_divisible_by_3 = Predicate->new( f => sub ($x) { $x % 3 != 0 } );
    my $is_less_than_20 = Predicate->new( f => sub ($x) { $x < 20 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $is_positive )
        ->grep( $is_not_divisible_by_3 )
        ->grep( $is_less_than_20 )
        ->to( Consumer->new( f => sub ($e) { push @results, $e } ) )

        ->build;
    for my $i (-5..25) {
        $publisher->submit($i);
    }
    $publisher->start;

    # Positive, not divisible by 3, less than 20
    # 1,2,4,5,7,8,10,11,13,14,16,17,19
    my @expected = grep { $_ > 0 && $_ % 3 != 0 && $_ < 20 } (-5..25);
    is_deeply(\@results, \@expected, 'multi-stage filtering works');
});

subtest('... test data validation and transformation', sub {
    my @valid_data;
    my @errors;

    # Scenario: Validate input, transform valid data, collect errors
    my $is_valid_hash = Predicate->new( f => sub ($x) {
        ref($x) eq 'HASH' && exists $x->{id} && exists $x->{value}
    });

    my $extract_and_format = Function->new( f => sub ($x) {
        +{ id => $x->{id}, doubled => $x->{value} * 2 }
    });

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $is_valid_hash )
        ->map( $extract_and_format )
        ->to( Consumer->new( f => sub ($e) { push @valid_data, $e } ) )

        ->build;
    $publisher->submit({ id => 1, value => 10 });
    $publisher->submit("invalid");
    $publisher->submit({ id => 2, value => 20 });
    $publisher->submit({ id => 3 });  # Missing value
    $publisher->submit({ id => 4, value => 30 });
    $publisher->start;

    is_deeply(\@valid_data, [
        { id => 1, doubled => 20 },
        { id => 2, doubled => 40 },
        { id => 4, doubled => 60 },
    ], 'data validation and transformation works');
});

subtest('... test reactive counter with feedback', sub {
    my @sequence;
    my $publisher = Flow::Publisher->new;

    my $counter = 0;
    my $generate_next = Consumer->new( f => sub ($e) {
        push @sequence, $e;
        $counter++;
        $publisher->submit($e + 1) if $counter < 10;
    });

    my $subscriber = Flow::Subscriber->new(
        consumer => $generate_next,
        request_size => 1,
    );

    $publisher->subscribe($subscriber);
    $publisher->submit(1);
    $publisher->start;

    is_deeply(\@sequence, [1..10], 'reactive counter with feedback works');
});

subtest('... test complex business logic pipeline', sub {
    my @processed_orders;

    # Scenario: Order processing system
    my $is_valid_order = Predicate->new( f => sub ($o) {
        ref($o) eq 'HASH' && $o->{amount} && $o->{amount} > 0
    });

    my $is_large_order = Predicate->new( f => sub ($o) {
        $o->{amount} > 100
    });

    my $add_priority = Function->new( f => sub ($o) {
        return { (map { ($_ => $o->{$_}) } sort keys $o->%*), priority => 'high' };
    });

    my $calculate_shipping = Function->new( f => sub ($o) {
        my $shipping = $o->{amount} > 200 ? 0 : 10;
        return { (map { ($_ => $o->{$_}) } sort keys $o->%*), shipping => $shipping, total => $o->{amount} + $shipping };
    });

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $is_valid_order )
        ->grep( $is_large_order )
        ->map( $add_priority )
        ->map( $calculate_shipping )
        ->to( Consumer->new( f => sub ($e) { push @processed_orders, $e } ) )

        ->build;
    $publisher->submit({ id => 1, amount => 50 });    # Too small
    $publisher->submit({ id => 2, amount => 150 });   # Large
    $publisher->submit({ id => 3, amount => -10 });   # Invalid
    $publisher->submit({ id => 4, amount => 250 });   # Large, free shipping
    $publisher->submit({ id => 5 });                  # Invalid
    $publisher->submit({ id => 6, amount => 120 });   # Large
    $publisher->start;

    is(scalar(@processed_orders), 3, 'correct number of orders processed');
    is($processed_orders[0]{priority}, 'high', 'priority added');
    is($processed_orders[0]{total}, 160, 'shipping calculated (150+10)');
    is($processed_orders[1]{total}, 250, 'free shipping for large order');
    is($processed_orders[2]{total}, 130, 'shipping calculated (120+10)');
});

subtest('... test sensor data processing', sub {
    my @alerts;
    my @readings;

    # Scenario: Process sensor data, detect anomalies
    my $is_valid_reading = Predicate->new( f => sub ($r) {
        ref($r) eq 'HASH' && defined $r->{temp}
    });

    my $is_anomaly = Predicate->new( f => sub ($r) {
        $r->{temp} > 100 || $r->{temp} < 0
    });

    my $create_alert = Function->new( f => sub ($r) {
        +{
            timestamp => time,
            sensor => $r->{sensor} // 'unknown',
            temp => $r->{temp},
            severity => $r->{temp} > 100 ? 'critical' : 'warning'
        }
    });

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $is_valid_reading )
        ->grep( $is_anomaly )
        ->map( $create_alert )
        ->to( Consumer->new( f => sub ($e) { push @alerts, $e } ) )

        ->build;
    $publisher->submit({ sensor => 'A', temp => 25 });
    $publisher->submit({ sensor => 'B', temp => 150 });
    $publisher->submit({ sensor => 'C', temp => -5 });
    $publisher->submit({ sensor => 'D', temp => 30 });
    $publisher->submit({ sensor => 'E', temp => 200 });
    $publisher->start;

    is(scalar(@alerts), 3, 'correct number of alerts');
    is($alerts[0]{severity}, 'critical', 'high temp alert');
    is($alerts[1]{severity}, 'warning', 'low temp alert');
    is($alerts[2]{severity}, 'critical', 'very high temp alert');
});

subtest('... test batch processing with completion', sub {
    my @batches;
    my $current_batch = [];

    my $batch_collector = Consumer->new( f => sub ($e) {
        push $current_batch->@*, $e;
        if (scalar($current_batch->@*) >= 5) {
            push @batches, [$current_batch->@*];
            $current_batch = [];
        }
    });

    my $subscriber = Flow::Subscriber->new(
        consumer => $batch_collector,
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    for my $i (1..13) {
        $publisher->submit($i);
    }

    # Deliver all items
    $publisher->start;

    # Flush final partial batch
    push @batches, [$current_batch->@*] if $current_batch->@*;

    # Now close
    $publisher->close;

    is(scalar(@batches), 3, 'correct number of batches');
    is_deeply($batches[0], [1,2,3,4,5], 'first batch');
    is_deeply($batches[1], [6,7,8,9,10], 'second batch');
    is_deeply($batches[2], [11,12,13], 'final partial batch');
});
}

say "# 040-flow-operations.t";
{
# Test Flow operations: map, filter, take, skip

## -------------------------------------------------------------------------
## Map Tests
## -------------------------------------------------------------------------

subtest('map - basic transformation', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->map(sub ($x) { $x * 2 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    # Submit values
    $publisher->submit($_) for 1 .. 5;
    $publisher->close;

    is_deeply(\@results, [2, 4, 6, 8, 10], 'map doubles each value');
});

subtest('map - with Function object', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->map(Function->new(f => sub ($x) { $x + 10 }))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 3;
    $publisher->close;

    is_deeply(\@results, [11, 12, 13], 'map with Function object');
});

subtest('map - chaining multiple maps', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->map(sub ($x) { $x * 2 })
        ->map(sub ($x) { $x + 1 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 4;
    $publisher->close;

    is_deeply(\@results, [3, 5, 7, 9], 'chained maps work correctly');
});

## -------------------------------------------------------------------------
## Filter (Grep) Tests
## -------------------------------------------------------------------------

subtest('filter - basic filtering', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->filter(sub ($x) { $x % 2 == 0 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [2, 4, 6, 8, 10], 'filter keeps even numbers');
});

subtest('filter - with Predicate object', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->filter(Predicate->new(f => sub ($x) { $x > 5 }))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [6, 7, 8, 9, 10], 'filter with Predicate object');
});

subtest('grep - alias for filter', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->grep(sub ($x) { $x < 5 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [1, 2, 3, 4], 'grep works as alias for filter');
});

subtest('filter - filters all out', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->filter(sub ($x) { $x > 100 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [], 'filter can filter out all elements');
});

## -------------------------------------------------------------------------
## Take Tests
## -------------------------------------------------------------------------

subtest('take - basic limiting', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->take(3)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [1, 2, 3], 'take limits to first 3 elements');
});

subtest('take - take more than available', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->take(10)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 5;
    $publisher->close;

    is_deeply(\@results, [1, 2, 3, 4, 5], 'take handles fewer elements than limit');
});

subtest('take - take zero elements', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->take(0)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 5;
    $publisher->close;

    is_deeply(\@results, [], 'take(0) emits no elements');
});

subtest('take - take one element', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->take(1)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 5;
    $publisher->close;

    is_deeply(\@results, [1], 'take(1) emits only first element');
});

## -------------------------------------------------------------------------
## Skip Tests
## -------------------------------------------------------------------------

subtest('skip - basic skipping', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->skip(3)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 6;
    $publisher->close;

    is_deeply(\@results, [4, 5, 6], 'skip skips first 3 elements');
});

subtest('skip - skip more than available', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->skip(10)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 5;
    $publisher->close;

    is_deeply(\@results, [], 'skip handles skipping more than available');
});

subtest('skip - skip zero elements', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->skip(0)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 5;
    $publisher->close;

    is_deeply(\@results, [1, 2, 3, 4, 5], 'skip(0) emits all elements');
});

subtest('skip - skip all but one', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->skip(4)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 5;
    $publisher->close;

    is_deeply(\@results, [5], 'skip can leave just one element');
});

## -------------------------------------------------------------------------
## Combined Operations Tests
## -------------------------------------------------------------------------

subtest('combined - map and filter', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->map(sub ($x) { $x * 2 })
        ->filter(sub ($x) { $x > 5 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 5;
    $publisher->close;

    is_deeply(\@results, [6, 8, 10], 'map then filter works');
});

subtest('combined - filter and map', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->filter(sub ($x) { $x % 2 == 0 })
        ->map(sub ($x) { $x * 10 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 5;
    $publisher->close;

    is_deeply(\@results, [20, 40], 'filter then map works');
});

subtest('combined - map, filter, take', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->map(sub ($x) { $x * 2 })
        ->filter(sub ($x) { $x % 3 == 0 })
        ->take(2)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [6, 12], 'map, filter, take chain');
});

subtest('combined - skip and take', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->skip(2)
        ->take(3)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [3, 4, 5], 'skip then take (slice operation)');
});

subtest('combined - all four operations', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->skip(1)              # Skip first element
        ->map(sub ($x) { $x * 2 })    # Double remaining
        ->filter(sub ($x) { $x > 5 }) # Keep > 5
        ->take(3)              # Take first 3
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [6, 8, 10], 'skip, map, filter, take chain');
});

subtest('combined - multiple maps and filters', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->map(sub ($x) { $x + 1 })
        ->filter(sub ($x) { $x % 2 == 0 })
        ->map(sub ($x) { $x / 2 })
        ->filter(sub ($x) { $x <= 3 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [1, 2, 3], 'multiple maps and filters');
});

## -------------------------------------------------------------------------
## Edge Cases
## -------------------------------------------------------------------------

subtest('edge - empty stream', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->map(sub ($x) { $x * 2 })
        ->filter(sub ($x) { $x > 0 })
        ->take(5)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->close;

    is_deeply(\@results, [], 'empty stream handled correctly');
});

subtest('edge - single element', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->map(sub ($x) { $x * 3 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit(7);
    $publisher->close;

    is_deeply(\@results, [21], 'single element stream works');
});

subtest('edge - take then skip (no output)', sub {
    my $publisher = Flow::Publisher->new;
    my @results;

    Flow->from($publisher)
        ->take(3)
        ->skip(5)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $publisher->submit($_) for 1 .. 10;
    $publisher->close;

    is_deeply(\@results, [], 'take then skip more than taken produces nothing');
});
}

say "# 041-flow-combining.t";
{
# Test Flow combining operations: merge, concat, zip

## -------------------------------------------------------------------------
## Merge Tests
## -------------------------------------------------------------------------

subtest('merge - two publishers', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->merge($pub1, $pub2))
        ->to(sub ($x) { push @results, $x })
        ->build;

    # Submit to both publishers
    $pub1->submit(1);
    $pub2->submit(10);
    $pub1->submit(2);
    $pub2->submit(20);
    $pub1->submit(3);

    # Close both
    $pub1->close;
    $pub2->close;

    # Results are interleaved
    is_deeply([sort { $a <=> $b } @results], [1, 2, 3, 10, 20], 'merge combines both publishers');
});

subtest('merge - three publishers', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my $pub3 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->merge($pub1, $pub2, $pub3))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit(1);
    $pub2->submit(10);
    $pub3->submit(100);
    $pub1->submit(2);
    $pub2->submit(20);

    $pub1->close;
    $pub2->close;
    $pub3->close;

    is_deeply([sort { $a <=> $b } @results], [1, 2, 10, 20, 100], 'merge works with three publishers');
});

subtest('merge - with operations', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->merge($pub1, $pub2))
        ->map(sub ($x) { $x * 2 })
        ->filter(sub ($x) { $x > 10 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit($_) for 1 .. 5;
    $pub2->submit($_) for 6 .. 10;

    $pub1->close;
    $pub2->close;

    is_deeply([sort { $a <=> $b } @results], [12, 14, 16, 18, 20], 'merge works with operations');
});

subtest('merge - one empty publisher', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->merge($pub1, $pub2))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit($_) for 1 .. 3;
    # pub2 is empty

    $pub1->close;
    $pub2->close;

    is_deeply(\@results, [1, 2, 3], 'merge handles empty publisher');
});

## -------------------------------------------------------------------------
## Concat Tests
## -------------------------------------------------------------------------

subtest('concat - two publishers', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->concat($pub1, $pub2))
        ->to(sub ($x) { push @results, $x })
        ->build;

    # Submit to first publisher
    $pub1->submit(1);
    $pub1->submit(2);
    $pub1->submit(3);
    $pub1->close;  # First must complete before second starts

    # Now submit to second
    $pub2->submit(10);
    $pub2->submit(20);
    $pub2->close;

    is_deeply(\@results, [1, 2, 3, 10, 20], 'concat emits first then second');
});

subtest('concat - three publishers', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my $pub3 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->concat($pub1, $pub2, $pub3))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit(1);
    $pub1->submit(2);
    $pub1->close;

    $pub2->submit(10);
    $pub2->close;

    $pub3->submit(100);
    $pub3->submit(200);
    $pub3->close;

    is_deeply(\@results, [1, 2, 10, 100, 200], 'concat works with three publishers');
});

subtest('concat - with operations', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->concat($pub1, $pub2))
        ->map(sub ($x) { $x * 2 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit($_) for 1 .. 3;
    $pub1->close;

    $pub2->submit($_) for 4 .. 6;
    $pub2->close;

    is_deeply(\@results, [2, 4, 6, 8, 10, 12], 'concat works with operations');
});

subtest('concat - first empty', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->concat($pub1, $pub2))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->close;  # Empty first publisher

    $pub2->submit($_) for 1 .. 3;
    $pub2->close;

    is_deeply(\@results, [1, 2, 3], 'concat handles empty first publisher');
});

subtest('concat - second empty', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->concat($pub1, $pub2))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit($_) for 1 .. 3;
    $pub1->close;

    $pub2->close;  # Empty second publisher

    is_deeply(\@results, [1, 2, 3], 'concat handles empty second publisher');
});

## -------------------------------------------------------------------------
## Zip Tests
## -------------------------------------------------------------------------

subtest('zip - two publishers with BiFunction', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->zip($pub1, $pub2, sub ($x1, $x2) {
        return "$x1-$x2";
    }))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit(1);
    $pub2->submit(10);
    $pub1->submit(2);
    $pub2->submit(20);
    $pub1->submit(3);
    $pub2->submit(30);

    $pub1->close;
    $pub2->close;

    is_deeply(\@results, ['1-10', '2-20', '3-30'], 'zip pairs up corresponding elements');
});

subtest('zip - uneven lengths', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->zip($pub1, $pub2, sub ($x1, $x2) {
        return $x1 + $x2;
    }))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit(1);
    $pub2->submit(10);
    $pub1->submit(2);
    $pub2->submit(20);
    $pub1->submit(3);
    # pub2 only has 2 elements

    $pub1->close;
    $pub2->close;

    is_deeply(\@results, [11, 22], 'zip completes when shortest completes');
});

subtest('zip - with BiFunction object', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->zip(
        $pub1, $pub2,
        BiFunction->new(f => sub ($x1, $x2) { $x1 * $x2 })
    ))
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit($_) for 1 .. 4;
    $pub2->submit($_) for 2 .. 5;

    $pub1->close;
    $pub2->close;

    is_deeply(\@results, [2, 6, 12, 20], 'zip works with BiFunction object');
});

subtest('zip - with operations', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->zip($pub1, $pub2, sub ($x1, $x2) {
        return [$x1, $x2];
    }))
        ->map(sub ($pair) { $pair->[0] + $pair->[1] })
        ->filter(sub ($sum) { $sum > 15 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit($_) for 1 .. 5;
    $pub2->submit($_) for 10 .. 14;

    $pub1->close;
    $pub2->close;

    # Pairs: (1,10)=11, (2,11)=13, (3,12)=15, (4,13)=17, (5,14)=19
    # Filter > 15: only 17 and 19 pass
    is_deeply(\@results, [17, 19], 'zip works with operations');
});

## -------------------------------------------------------------------------
## Combined Tests
## -------------------------------------------------------------------------

subtest('merge then take', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->merge($pub1, $pub2))
        ->take(5)
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit($_) for 1 .. 10;
    $pub2->submit($_) for 11 .. 20;

    $pub1->close;
    $pub2->close;

    is(scalar(@results), 5, 'merge with take limits output');
});

subtest('concat then filter', sub {
    my $pub1 = Flow::Publisher->new;
    my $pub2 = Flow::Publisher->new;
    my @results;

    Flow->from(Flow::Publishers->concat($pub1, $pub2))
        ->filter(sub ($x) { $x % 2 == 0 })
        ->to(sub ($x) { push @results, $x })
        ->build;

    $pub1->submit($_) for 1 .. 5;
    $pub1->close;

    $pub2->submit($_) for 6 .. 10;
    $pub2->close;

    is_deeply(\@results, [2, 4, 6, 8, 10], 'concat with filter');
});
}
say "1..$tests";
