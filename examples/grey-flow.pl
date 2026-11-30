# grey-static's concurrency, Flow: publishers, subscribers, subscriptions and the operations: from stevan/grey-static (a2f7ad5),
# lib/grey/static/concurrency/util/ and reactive/ (the classes, the same in
# each of grey-executor, grey-flow and grey-flow-more), with the tests of
# t/grey/static/04-concurrency/ 001, 002, 004, 005 and 008 to 013. Not the actors, which wait for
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

# bend: package TestOperation { class TestOperation ... }, in a test, at the top
# (package, step 18; a class stands at the top level, step 17a)
class TestOperation :isa(Flow::Operation) {
        method apply ($e) {
            $self->submit( $e * 2 );
        }
    }

# bend: package FilterOddsOperation { class FilterOddsOperation ... }, in a test, at the top
# (package, step 18; a class stands at the top level, step 17a)
class FilterOddsOperation :isa(Flow::Operation) {
        method apply ($e) {
            $self->submit( $e ) if $e % 2 == 0;
        }
    }

# bend: package MultiplyingOperation { class MultiplyingOperation ... }, in a test, at the top
# (package, step 18; a class stands at the top level, step 17a)
class MultiplyingOperation :isa(Flow::Operation) {
        method apply ($e) {
            $self->submit( $e );
            $self->submit( $e * 10 );
        }
    }

say "# 001-basic.t";
{
my @grepped;
my @mapped;
my @seen;

my $publisher  = Flow
    ->from(Flow::Publisher->new)
    ->grep(sub ($e) {
        push @grepped => $e;
        ($e % 2) == 0
    })
    ->map(sub ($e) {
        push @mapped => $e;
        $e * 2
    })
    ->to(sub ($e) {
        push @seen => $e;
    })
    ->build
;

foreach ( 1 .. 10 ) {
    $publisher->submit( $_ );
}

$publisher->start;
$publisher->close;

is_deeply(\@grepped, [1 .. 10], '... got the expected grepped');
is_deeply(\@mapped,  [2,4,6,8,10], '... got the expected mapped');
is_deeply(\@seen,    [4,8,12,16,20], '... got the expected seen');
}

say "# 002-basic.t";
{
my @grepped1;
my @grepped2;
my @mapped1;
my @mapped2;
my @seen;

my $publisher  = Flow
    ->from(Flow::Publisher->new)
    ->grep(sub ($e) {
        push @grepped1 => $e;
        ($e % 2) == 0
    })
    ->map(sub ($e) {
        push @mapped1 => $e;
        $e * 2
    })
    ->map(sub ($e) {
        push @mapped2 => $e;
        $e * 100
    })
    ->grep(sub ($e) {
        push @grepped2 => $e;
        $e > 1000
    })
    ->to(sub ($e) {
        push @seen => $e;
    })
    ->build
;

foreach ( 1 .. 10 ) {
    $publisher->submit( $_ );
}

$publisher->start;
$publisher->close;

is_deeply(\@grepped1, [1 .. 10], '... got the expected grepped(1)');
is_deeply(\@mapped1,  [2,4,6,8,10], '... got the expected mapped(1)');
is_deeply(\@mapped2,  [4,8,12,16,20], '... got the expected mapped(2)');
is_deeply(\@grepped2, [400,800,1200,1600,2000], '... got the expected grepped(2)');
is_deeply(\@seen,     [1200,1600,2000], '... got the expected seen');
}

say "# 004-basic.t";
{
my @seen;

my $publisher  = Flow::Publisher->new;
my $subscriber = Flow::Subscriber->new(
    request_size => 2,
    consumer => Consumer->new( f => sub ($e) {
        push @seen => $e;
    })
);

$publisher->subscribe($subscriber);

foreach ( 1 .. 10 ) {
    $publisher->submit( $_ );
}

$publisher->start;
$publisher->close;

is_deeply(\@seen, [1 .. 10], '... got the expected seen');
}

say "# 005-ping-pong.t";
{
my @seen;

my $publisher  = Flow::Publisher->new;
my $subscriber = Flow::Subscriber->new(
    request_size => 1,
    consumer => Consumer->new( f => sub ($e) {
        push @seen => $e;
        $publisher->submit( $e + 1 ) unless $e >= 10;
    })
);
$publisher->subscribe($subscriber);

$publisher->submit( 1 );

$publisher->start;
$publisher->close;

is_deeply(\@seen, [1 .. 10], '... got the expected seen');
}

say "# 008-publisher.t";
{
subtest('... test Publisher creation', sub {
    my $publisher = Flow::Publisher->new;
    ok($publisher, 'created a Publisher');
    isa_ok($publisher->executor, 'Executor', 'has an executor');
    is($publisher->subscription, undef, 'no subscription initially');
});

subtest('... test Publisher submit and buffer', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    # Subscribe first, then submit
    $publisher->subscribe($subscriber);

    $publisher->submit(10);
    $publisher->submit(20);
    $publisher->submit(30);

    $publisher->start;

    is_deeply(\@collected, [10, 20, 30], 'buffered items delivered to subscriber');
});

subtest('... test Publisher subscribe/unsubscribe', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 5,
    );

    $publisher->subscribe($subscriber);
    ok($publisher->subscription, 'subscription created');
    isa_ok($publisher->subscription, 'Flow::Subscription', 'correct subscription type');

    $publisher->submit(100);
    $publisher->start;

    is_deeply(\@collected, [100], 'subscriber received data');

    # Unsubscribe
    my $old_subscription = $publisher->subscription;
    $publisher->unsubscribe($old_subscription);
    is($publisher->subscription, undef, 'subscription cleared after unsubscribe');
});

subtest('... test Publisher with no subscriber', sub {
    my $publisher = Flow::Publisher->new;

    # Should be able to submit without subscriber (buffering)
    lives_ok(sub { $publisher->submit(1) }, 'submit without subscriber lives');
    lives_ok(sub { $publisher->submit(2) }, 'submit another without subscriber lives');

    # Items submitted before subscription are buffered and will be delivered
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $publisher->submit(3);
    $publisher->submit(4);
    $publisher->start;

    is_deeply(\@collected, [1, 2, 3, 4], 'all buffered items delivered including pre-subscription items');
});

subtest('... test Publisher close', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);

    # Deliver some items first
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->start;

    is_deeply(\@collected, [1, 2], 'items delivered before close');

    # Submit more items then close
    $publisher->submit(3);
    $publisher->submit(4);

    # Note: close() now delivers buffered items before completing
    $publisher->close;

    is_deeply(\@collected, [1, 2, 3, 4], 'close delivers remaining buffer items');
});

subtest('... test Publisher executor integration', sub {
    my $publisher = Flow::Publisher->new;
    my $executor = $publisher->executor;

    isa_ok($executor, 'Executor', 'has executor');

    my @order;
    $executor->next_tick(sub { push @order, 'first' });
    $executor->next_tick(sub { push @order, 'second' });

    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    $publisher->subscribe($subscriber);
    $publisher->submit(100);
    $publisher->start;

    # Executor callbacks and drain_buffer should all execute
    ok(scalar(@order) >= 2, 'executor callbacks executed');
    is_deeply(\@collected, [100], 'data delivered');
});

subtest('... test Publisher multiple submits between ticks', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 100,
    );

    $publisher->subscribe($subscriber);

    # Submit multiple items
    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..10], 'all items delivered in order');
});

subtest('... test Publisher with slow consumer (backpressure)', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

    # Request only 2 items at a time
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 2,
    );

    $publisher->subscribe($subscriber);

    # Submit 5 items
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);
    $publisher->submit(4);
    $publisher->submit(5);

    $publisher->start;

    # All items should eventually be delivered
    is_deeply(\@collected, [1, 2, 3, 4, 5], 'all items delivered despite backpressure');
});
}

say "# 009-subscriber.t";
{
subtest('... test Subscriber creation with defaults', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
    );

    ok($subscriber, 'created a Subscriber');
    is($subscriber->request_size, 1, 'default request_size is 1');
    isa_ok($subscriber->consumer, 'Consumer', 'has a consumer');
});

subtest('... test Subscriber with custom request_size', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 5,
    );

    is($subscriber->request_size, 5, 'custom request_size set correctly');
});

subtest('... test Subscriber on_subscribe', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 3,
    );

    my $publisher = Flow::Publisher->new;
    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => Executor->new,
    );

    # on_subscribe should be called by subscription
    $subscriber->on_subscribe($subscription);

    # This should have triggered initial request
    # We can't directly test $count (private field), but we can test behavior
    ok(1, 'on_subscribe executed without error');
});

subtest('... test Subscriber on_next processing', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    # Submit items through publisher (which triggers on_next internally)
    $publisher->submit(100);
    $publisher->submit(200);
    $publisher->start;

    is_deeply(\@collected, [100, 200], 'on_next processed elements');
});

subtest('... test Subscriber backpressure with request_size=1', sub {
    my @collected;
    my $request_count = 0;

    # Track requests by wrapping subscription
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 1,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);
    $publisher->start;

    is_deeply(\@collected, [1, 2, 3], 'all items processed with request_size=1');
});

subtest('... test Subscriber backpressure with request_size=2', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 2,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    for my $i (1..6) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..6], 'all items processed with request_size=2');
    is(scalar(@collected), 6, 'correct number of items');
});

subtest('... test Subscriber on_completed', sub {
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    $publisher->submit(1);
    $publisher->submit(2);

    # Deliver items before closing
    $publisher->start;

    is_deeply(\@collected, [1, 2], 'items processed');

    # close() will call on_completed on the subscription
    $publisher->close;

    # Test passes if close executes without error
    ok(1, 'close executed and called on_completed');
});

subtest('... test Subscriber on_error', sub {
    my @collected;
    my $error_received;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    # Manually trigger error
    lives_ok(sub {
        $subscriber->on_error("test error");
    }, 'on_error executed without dying');
});

subtest('... test Subscriber with Consumer that throws', sub {
    my @collected;
    my $exception_thrown = 0;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) {
            push @collected, $e;
            die "consumer error" if $e == 2;
        }),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);

    # The error should propagate through the executor
    dies_ok(sub {
        $publisher->start;
    }, 'error in consumer propagates');

    # First item should be collected before error
    is($collected[0], 1, 'first item processed before error');
});

subtest('... test Subscriber on_unsubscribe', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 5,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    $publisher->submit(100);
    $publisher->start;

    is_deeply(\@collected, [100], 'item processed');

    # Unsubscribe
    $publisher->unsubscribe($publisher->subscription);
    $subscriber->on_unsubscribe();

    # Subscription should be cleared (internal state)
    ok(1, 'on_unsubscribe executed without error');
});

subtest('... test Subscriber with large request_size', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 1000,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    for my $i (1..100) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [1..100], 'all 100 items processed with large request_size');
});

subtest('... test Subscriber with Function-based Consumer', sub {
    my @collected;

    # Use Function instead of Consumer directly
    my $func = Function->new( f => sub ($e) { push @collected, $e * 2 } );
    my $consumer = Consumer->new( f => sub ($e) { $func->apply($e) } );

    my $subscriber = Flow::Subscriber->new(
        consumer => $consumer,
        request_size => 5,
    );

    my $publisher = Flow::Publisher->new;
    $publisher->subscribe($subscriber);

    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);
    $publisher->start;

    is_deeply(\@collected, [2, 4, 6], 'function-based consumer works');
});
}

say "# 010-subscription.t";
{
subtest('... test Subscription creation', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 5,
    );
    my $executor = Executor->new;

    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => $executor,
    );
    $subscriber->on_subscribe($subscription);

    ok($subscription, 'created a Subscription');
    is($subscription->publisher, $publisher, 'publisher set correctly');
    is($subscription->subscriber, $subscriber, 'subscriber set correctly');
    is($subscription->executor, $executor, 'executor set correctly');
});

subtest('... test Subscription request mechanism', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 1,
    );

    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => $publisher->executor,
    );
    $subscriber->on_subscribe($subscription);

    # Request items
    $subscription->request(3);

    # Offer items to subscription
    $subscription->offer(10);
    $subscription->offer(20);
    $subscription->offer(30);

    $publisher->executor->run;

    is_deeply(\@collected, [10, 20, 30], 'requested items delivered');
});

subtest('... test Subscription backpressure with buffering', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 0,  # Don't auto-request on subscribe
    );

    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => $publisher->executor,
    );
    $subscriber->on_subscribe($subscription);

    # Don't request anything yet - items should buffer
    $subscription->offer(1);
    $subscription->offer(2);
    $subscription->offer(3);

    $publisher->executor->run;

    is_deeply(\@collected, [], 'no items delivered without request');

    # Now request some items
    $subscription->request(2);
    $publisher->executor->run;

    is_deeply(\@collected, [1, 2], 'first 2 items delivered after request');

    # Request remaining
    $subscription->request(10);
    $publisher->executor->run;

    is_deeply(\@collected, [1, 2, 3], 'remaining items delivered');
});

subtest('... test Subscription offer and drain_buffer', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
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

    $subscription->request(5);

    # Offer multiple items
    for my $i (1..5) {
        $subscription->offer($i);
    }

    $publisher->executor->run;

    is_deeply(\@collected, [1..5], 'all offered items delivered');
});

subtest('... test Subscription cancel', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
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

    # Cancel before running
    $subscription->cancel;

    # After cancel, on_unsubscribe should be called
    # We can't test internal state directly, but we can verify it doesn't crash
    lives_ok(sub {
        $publisher->executor->run;
    }, 'cancel executes without error');
});

subtest('... test Subscription on_next delivery', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 1,
    );

    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => $publisher->executor,
    );
    $subscriber->on_subscribe($subscription);

    $subscription->request(3);

    # Manually call on_next
    $subscription->on_next(100);
    $subscription->on_next(200);
    $subscription->on_next(300);

    $publisher->executor->run;

    is_deeply(\@collected, [100, 200, 300], 'on_next delivered items to subscriber');
});

subtest('... test Subscription on_completed', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $completed = 0;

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

    $subscription->request(2);
    $subscription->offer(1);
    $subscription->offer(2);

    # Signal completion
    $subscription->on_completed;

    $publisher->executor->run;

    is_deeply(\@collected, [1, 2], 'items delivered before completion');
});

subtest('... test Subscription on_error', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;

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

    $subscription->request(2);
    $subscription->offer(1);

    # Signal error
    lives_ok(sub {
        $subscription->on_error("test error");
    }, 'on_error executes without dying');

    $publisher->executor->run;

    is_deeply(\@collected, [1], 'items before error were delivered');
});

subtest('... test Subscription with zero requests', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 0,  # Don't auto-request on subscribe
    );

    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => $publisher->executor,
    );
    $subscriber->on_subscribe($subscription);

    # Don't request anything
    $subscription->offer(1);
    $subscription->offer(2);

    $publisher->executor->run;

    is_deeply(\@collected, [], 'no items delivered without request');
});

subtest('... test Subscription request more than offered', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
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

    # Request 10 items
    $subscription->request(10);

    # But only offer 3
    $subscription->offer(1);
    $subscription->offer(2);
    $subscription->offer(3);

    $publisher->executor->run;

    is_deeply(\@collected, [1, 2, 3], 'only offered items delivered');
});

subtest('... test Subscription multiple request calls', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 1,
    );

    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => $publisher->executor,
    );
    $subscriber->on_subscribe($subscription);

    # Request in batches
    $subscription->request(2);
    $subscription->offer(1);
    $subscription->offer(2);
    $publisher->executor->run;

    is_deeply(\@collected, [1, 2], 'first batch delivered');

    $subscription->request(2);
    $subscription->offer(3);
    $subscription->offer(4);
    $publisher->executor->run;

    is_deeply(\@collected, [1, 2, 3, 4], 'second batch delivered');
});

subtest('... test Subscription buffer overflow behavior', sub {
    my $publisher = Flow::Publisher->new;
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 0,  # Don't auto-request on subscribe
    );

    my $subscription = Flow::Subscription->new(
        publisher => $publisher,
        subscriber => $subscriber,
        executor => $publisher->executor,
    );
    $subscriber->on_subscribe($subscription);

    # Offer many items without request - they should buffer
    for my $i (1..100) {
        $subscription->offer($i);
    }

    $publisher->executor->run;
    is_deeply(\@collected, [], 'no items delivered without request');

    # Request all
    $subscription->request(1000);
    $publisher->executor->run;

    is_deeply(\@collected, [1..100], 'all buffered items eventually delivered');
});
}

say "# 011-operation.t";
{
# Create a test operation that doubles values
# (class TestOperation is at the top of the program)

# Create a test operation that filters out odds
# (class FilterOddsOperation is at the top of the program)

# Create a test operation that generates multiple outputs
# (class MultiplyingOperation is at the top of the program)

subtest('... test Operation creation', sub {
    my $op = TestOperation->new;
    ok($op, 'created an Operation');
    isa_ok($op->executor, 'Executor', 'has an executor');
    is($op->downstream, undef, 'no downstream initially');
    is($op->upstream, undef, 'no upstream initially');
});

subtest('... test Operation apply and submit', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $op = TestOperation->new;
    $op->subscribe($subscriber);

    # Manually trigger apply
    $op->apply(5);
    $op->executor->run;

    is_deeply(\@collected, [10], 'apply doubled value and submitted');
});

subtest('... test Operation as middleware in pipeline', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    my $op = TestOperation->new;

    # Connect: Publisher -> Operation -> Subscriber
    $op->subscribe($subscriber);
    $publisher->subscribe($op);

    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);

    $publisher->start;

    is_deeply(\@collected, [2, 4, 6], 'operation transformed values in pipeline');
});

subtest('... test Operation subscribe sets downstream', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $op = TestOperation->new;
    $op->subscribe($subscriber);

    ok($op->downstream, 'downstream set after subscribe');
    isa_ok($op->downstream, 'Flow::Subscription', 'downstream is a subscription');
});

subtest('... test Operation on_subscribe sets upstream', sub {
    my $publisher = Flow::Publisher->new;
    my $op = TestOperation->new;

    $publisher->subscribe($op);

    # Need to run executor for on_subscribe to complete
    $publisher->executor->run;

    ok($op->upstream, 'upstream set after on_subscribe');
    isa_ok($op->upstream, 'Flow::Subscription', 'upstream is a subscription');
});

subtest('... test Operation executor chain linking', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    my $op = TestOperation->new;

    $op->subscribe($subscriber);
    $publisher->subscribe($op);

    # Executors should be linked
    my $pub_exec = $publisher->executor;
    my $op_exec = $op->executor;

    # The operation's executor should be linked to publisher's
    $publisher->submit(5);
    $publisher->start;

    is_deeply(\@collected, [10], 'executor chain works correctly');
});

subtest('... test Operation unsubscribe', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    my $op = TestOperation->new;

    $op->subscribe($subscriber);
    $publisher->subscribe($op);

    $publisher->submit(1);
    $publisher->start;

    is_deeply(\@collected, [2], 'initial value processed');

    # Unsubscribe the operation from its downstream
    $op->unsubscribe($op->downstream);

    # Upstream should be cancelled
    lives_ok(sub {
        $publisher->submit(2);
        $publisher->start;
    }, 'unsubscribe executes without error');
});

subtest('... test Operation on_next propagation', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    my $op = TestOperation->new;

    $op->subscribe($subscriber);
    $publisher->subscribe($op);

    # Run executor to complete subscriptions
    $publisher->executor->run;

    # Manually call on_next
    $op->on_next(7);
    $op->executor->run;

    is_deeply(\@collected, [14], 'on_next triggered apply and submission');
});

subtest('... test Operation on_completed propagation', sub {
    my @collected;

    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    my $op = TestOperation->new;

    $op->subscribe($subscriber);
    $publisher->subscribe($op);

    $publisher->submit(1);
    $publisher->start;

    is_deeply(\@collected, [2], 'value processed');

    # close() will propagate on_completed through the operation
    $publisher->close;

    ok(1, 'completion propagated through operation');
});

subtest('... test Operation on_error propagation', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $op = TestOperation->new;
    $op->subscribe($subscriber);

    lives_ok(sub {
        $op->on_error("test error");
    }, 'on_error propagates without dying');

    $op->executor->run;
});

subtest('... test Operation with filtering', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $publisher = Flow::Publisher->new;
    my $op = FilterOddsOperation->new;

    $op->subscribe($subscriber);
    $publisher->subscribe($op);

    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [2, 4, 6, 8, 10], 'filtering operation works');
});

subtest('... test Operation with multiple outputs per input', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 100,
    );

    my $publisher = Flow::Publisher->new;
    my $op = MultiplyingOperation->new;

    $op->subscribe($subscriber);
    $publisher->subscribe($op);

    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);

    $publisher->start;

    is_deeply(\@collected, [1, 10, 2, 20, 3, 30], 'operation can emit multiple values');
});

subtest('... test Operation chaining multiple operations', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 100,
    );

    my $publisher = Flow::Publisher->new;
    my $op1 = TestOperation->new;        # doubles
    my $op2 = FilterOddsOperation->new;  # filters odds
    my $op3 = TestOperation->new;        # doubles again

    # Chain: Publisher -> op1 -> op2 -> op3 -> Subscriber
    $op3->subscribe($subscriber);
    $op2->subscribe($op3);
    $op1->subscribe($op2);
    $publisher->subscribe($op1);

    for my $i (1..5) {
        $publisher->submit($i);
    }

    $publisher->start;

    # 1->2->keep->4, 2->4->keep->8, 3->6->keep->12, 4->8->keep->16, 5->10->keep->20
    is_deeply(\@collected, [4, 8, 12, 16, 20], 'chained operations work correctly');
});

subtest('... test Operation buffer behavior', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 1,  # Request one at a time
    );

    my $publisher = Flow::Publisher->new;
    my $op = MultiplyingOperation->new;  # Emits 2 values per input

    $op->subscribe($subscriber);
    $publisher->subscribe($op);

    # Run executor to complete subscriptions
    $publisher->executor->run;

    $op->on_next(1);
    $op->executor->run;

    is_deeply(\@collected, [1, 10], 'buffering works with backpressure');
});
}

say "# 012-operation-map.t";
{
subtest('... test Map operation creation', sub {
    my $f = Function->new( f => sub ($x) { $x * 2 } );
    my $map = Flow::Operation::Map->new( f => $f );

    ok($map, 'created a Map operation');
    isa_ok($map, 'Flow::Operation::Map', 'correct type');
    isa_ok($map, 'Flow::Operation', 'inherits from Operation');
});

subtest('... test Map with doubling function', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $f = Function->new( f => sub ($x) { $x * 2 } );
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);

    $map->apply(5);
    $map->apply(10);
    $map->apply(15);

    $map->executor->run;

    is_deeply(\@collected, [10, 20, 30], 'map doubled all values');
});

subtest('... test Map in Flow pipeline', sub {
    my @collected;

    my $f = Function->new( f => sub ($x) { $x * 3 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);

    $publisher->start;

    is_deeply(\@collected, [3, 6, 9], 'map in flow tripled values');
});

subtest('... test Map with string transformation', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $f = Function->new( f => sub ($x) { uc($x) } );
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);

    $map->apply("hello");
    $map->apply("world");

    $map->executor->run;

    is_deeply(\@collected, ["HELLO", "WORLD"], 'map transformed strings to uppercase');
});

subtest('... test Map with complex transformation', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    # Transform number to hash
    my $f = Function->new( f => sub ($x) { +{ value => $x, squared => $x * $x } } );
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);

    $map->apply(2);
    $map->apply(3);

    $map->executor->run;

    is_deeply(\@collected, [
        { value => 2, squared => 4 },
        { value => 3, squared => 9 },
    ], 'map created complex objects');
});

subtest('... test Map chaining', sub {
    my @collected;

    my $f1 = Function->new( f => sub ($x) { $x * 2 } );
    my $f2 = Function->new( f => sub ($x) { $x + 10 } );
    my $f3 = Function->new( f => sub ($x) { $x * $x } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->map( $f1 )
        ->map( $f2 )
        ->map( $f3 )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    $publisher->submit(1);
    $publisher->submit(2);
    $publisher->submit(3);

    $publisher->start;

    # 1: 1*2=2, 2+10=12, 12*12=144
    # 2: 2*2=4, 4+10=14, 14*14=196
    # 3: 3*2=6, 6+10=16, 16*16=256
    is_deeply(\@collected, [144, 196, 256], 'chained maps applied in order');
});

subtest('... test Map with identity function', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $f = Function->new( f => sub ($x) { $x } );
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);

    $map->apply(10);
    $map->apply(20);

    $map->executor->run;

    is_deeply(\@collected, [10, 20], 'identity map preserves values');
});

subtest('... test Map with function that returns undef', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $f = Function->new( f => sub ($x) { return undef } );
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);

    $map->apply(10);
    $map->apply(20);

    $map->executor->run;

    is_deeply(\@collected, [undef, undef], 'map can return undef');
});

subtest('... test Map with function that throws', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $f = Function->new( f => sub ($x) {
        die "error on value 2" if $x == 2;
        return $x * 10;
    });
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);

    dies_ok(sub {
        $map->apply(1);
        $map->apply(2);  # Will throw
        $map->apply(3);
        $map->executor->run;
    }, 'map propagates exception from function');

    # Due to async executor, error may occur before first value completes
    ok(1, 'error correctly propagated');
});

subtest('... test Map with BiFunction composition', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    # Create a composed function
    my $double = Function->new( f => sub ($x) { $x * 2 } );
    my $add_one = Function->new( f => sub ($x) { $x + 1 } );
    my $composed = Function->new( f => sub ($x) { $add_one->apply($double->apply($x)) } );

    my $map = Flow::Operation::Map->new( f => $composed );

    $map->subscribe($subscriber);

    $map->apply(1);
    $map->apply(2);
    $map->apply(3);

    $map->executor->run;

    is_deeply(\@collected, [3, 5, 7], 'composed function works in map');
});

subtest('... test Map with array transformation', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    # Transform single value to array
    my $f = Function->new( f => sub ($x) { [$x, $x * 2, $x * 3] } );
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);

    $map->apply(2);
    $map->apply(3);

    $map->executor->run;

    is_deeply(\@collected, [
        [2, 4, 6],
        [3, 6, 9],
    ], 'map can transform to arrays');
});

subtest('... test Map with stateful function', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    # Function with state (counter)
    my $counter = 0;
    my $f = Function->new( f => sub ($x) { $counter++; return "$x-$counter" } );
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);

    $map->apply("a");
    $map->apply("b");
    $map->apply("c");

    $map->executor->run;

    is_deeply(\@collected, ["a-1", "b-2", "c-3"], 'stateful function maintains state');
});

subtest('... test Map with backpressure', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 2,  # Request 2 at a time
    );

    my $f = Function->new( f => sub ($x) { $x * 100 } );
    my $map = Flow::Operation::Map->new( f => $f );

    $map->subscribe($subscriber);

    for my $i (1..5) {
        $map->apply($i);
    }

    $map->executor->run;

    is_deeply(\@collected, [100, 200, 300, 400, 500], 'map respects backpressure');
});
}

say "# 013-operation-grep.t";
{
subtest('... test Grep operation creation', sub {
    my $p = Predicate->new( f => sub ($x) { $x > 5 } );
    my $grep = Flow::Operation::Grep->new( f => $p );

    ok($grep, 'created a Grep operation');
    isa_ok($grep, 'Flow::Operation::Grep', 'correct type');
    isa_ok($grep, 'Flow::Operation', 'inherits from Operation');
});

subtest('... test Grep filtering even numbers', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $p = Predicate->new( f => sub ($x) { $x % 2 == 0 } );
    my $grep = Flow::Operation::Grep->new( f => $p );

    $grep->subscribe($subscriber);

    for my $i (1..10) {
        $grep->apply($i);
    }

    $grep->executor->run;

    is_deeply(\@collected, [2, 4, 6, 8, 10], 'grep filtered to even numbers');
});

subtest('... test Grep filtering odd numbers', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $p = Predicate->new( f => sub ($x) { $x % 2 != 0 } );
    my $grep = Flow::Operation::Grep->new( f => $p );

    $grep->subscribe($subscriber);

    for my $i (1..10) {
        $grep->apply($i);
    }

    $grep->executor->run;

    is_deeply(\@collected, [1, 3, 5, 7, 9], 'grep filtered to odd numbers');
});

subtest('... test Grep in Flow pipeline', sub {
    my @collected;

    my $p = Predicate->new( f => sub ($x) { $x > 5 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $p )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [6, 7, 8, 9, 10], 'grep in flow filtered values > 5');
});

subtest('... test Grep with string predicate', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $p = Predicate->new( f => sub ($x) { length($x) > 3 } );
    my $grep = Flow::Operation::Grep->new( f => $p );

    $grep->subscribe($subscriber);

    $grep->apply("hi");
    $grep->apply("hello");
    $grep->apply("bye");
    $grep->apply("world");

    $grep->executor->run;

    is_deeply(\@collected, ["hello", "world"], 'grep filtered by string length');
});

subtest('... test Grep filters all out', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $p = Predicate->new( f => sub ($x) { $x > 100 } );
    my $grep = Flow::Operation::Grep->new( f => $p );

    $grep->subscribe($subscriber);

    for my $i (1..10) {
        $grep->apply($i);
    }

    $grep->executor->run;

    is_deeply(\@collected, [], 'grep filtered out all values');
});

subtest('... test Grep allows all through', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $p = Predicate->new( f => sub ($x) { 1 } );  # Always true
    my $grep = Flow::Operation::Grep->new( f => $p );

    $grep->subscribe($subscriber);

    for my $i (1..5) {
        $grep->apply($i);
    }

    $grep->executor->run;

    is_deeply(\@collected, [1, 2, 3, 4, 5], 'grep allowed all values through');
});

subtest('... test Grep with map combination', sub {
    my @collected;

    my $p = Predicate->new( f => sub ($x) { $x % 2 == 0 } );
    my $f = Function->new( f => sub ($x) { $x * 10 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $p )
        ->map( $f )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    is_deeply(\@collected, [20, 40, 60, 80, 100], 'grep then map pipeline works');
});

subtest('... test Grep with map then grep', sub {
    my @collected;

    my $f = Function->new( f => sub ($x) { $x * 2 } );
    my $p1 = Predicate->new( f => sub ($x) { $x < 10 } );
    my $p2 = Predicate->new( f => sub ($x) { $x % 4 == 0 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $p1 )
        ->map( $f )
        ->grep( $p2 )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    # 1..9 pass first grep, doubled to 2,4,6,8,10,12,14,16,18
    # Then filter to multiples of 4: 4,8,12,16
    is_deeply(\@collected, [4, 8, 12, 16], 'grep->map->grep pipeline works');
});

subtest('... test Grep with complex predicate', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    # Complex predicate: divisible by 3 or 5
    my $p = Predicate->new( f => sub ($x) { $x % 3 == 0 || $x % 5 == 0 } );
    my $grep = Flow::Operation::Grep->new( f => $p );

    $grep->subscribe($subscriber);

    for my $i (1..15) {
        $grep->apply($i);
    }

    $grep->executor->run;

    is_deeply(\@collected, [3, 5, 6, 9, 10, 12, 15], 'complex predicate works');
});

subtest('... test Grep with predicate that throws', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    my $p = Predicate->new( f => sub ($x) {
        die "error on value 3" if $x == 3;
        return $x % 2 == 0;
    });
    my $grep = Flow::Operation::Grep->new( f => $p );

    $grep->subscribe($subscriber);

    dies_ok(sub {
        $grep->apply(1);
        $grep->apply(2);
        $grep->apply(3);  # Will throw
        $grep->apply(4);
        $grep->executor->run;
    }, 'grep propagates exception from predicate');

    # Due to async executor, error may occur before values complete
    ok(1, 'error correctly propagated');
});

subtest('... test Grep with stateful predicate', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    # Predicate with state - only allow first 3 items
    my $count = 0;
    my $p = Predicate->new( f => sub ($x) { ++$count <= 3 } );
    my $grep = Flow::Operation::Grep->new( f => $p );

    $grep->subscribe($subscriber);

    for my $i (1..10) {
        $grep->apply($i);
    }

    $grep->executor->run;

    is_deeply(\@collected, [1, 2, 3], 'stateful predicate works');
});

subtest('... test Grep with negate predicate', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 10,
    );

    # Use negate to invert the predicate
    my $is_even = Predicate->new( f => sub ($x) { $x % 2 == 0 } );
    my $is_odd = $is_even->not;

    my $grep = Flow::Operation::Grep->new( f => $is_odd );

    $grep->subscribe($subscriber);

    for my $i (1..10) {
        $grep->apply($i);
    }

    $grep->executor->run;

    is_deeply(\@collected, [1, 3, 5, 7, 9], 'negated predicate works');
});

subtest('... test Grep with backpressure', sub {
    my @collected;
    my $subscriber = Flow::Subscriber->new(
        consumer => Consumer->new( f => sub ($e) { push @collected, $e } ),
        request_size => 2,  # Request 2 at a time
    );

    my $p = Predicate->new( f => sub ($x) { $x % 2 == 0 } );
    my $grep = Flow::Operation::Grep->new( f => $p );

    $grep->subscribe($subscriber);

    for my $i (1..10) {
        $grep->apply($i);
    }

    $grep->executor->run;

    is_deeply(\@collected, [2, 4, 6, 8, 10], 'grep respects backpressure');
});

subtest('... test Grep chaining multiple greps', sub {
    my @collected;

    my $p1 = Predicate->new( f => sub ($x) { $x > 3 } );
    my $p2 = Predicate->new( f => sub ($x) { $x < 8 } );
    my $p3 = Predicate->new( f => sub ($x) { $x % 2 == 0 } );

    my $publisher = Flow->from( Flow::Publisher->new )
        ->grep( $p1 )
        ->grep( $p2 )
        ->grep( $p3 )
        ->to( Consumer->new( f => sub ($e) { push @collected, $e } ) )

        ->build;
    for my $i (1..10) {
        $publisher->submit($i);
    }

    $publisher->start;

    # Filter: > 3, < 8, even -> [4, 6]
    is_deeply(\@collected, [4, 6], 'chained greps work correctly');
});
}
say "1..$tests";
