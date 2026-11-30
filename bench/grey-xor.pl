# bench: port
# sizes: 300 600 1200
# grey-static's Matrix and Vector (examples/grey-matrix.pl) training a
# network on XOR for SIZE epochs: p5-matrix-utils' examples/xor_training.pl
# (stevan/p5-matrix-utils), its class as written but for the bends, each
# marked. A network of 2, 4 and 2, so that its time is in the tensor
# classes' objects and methods more than in their arithmetic.
# bend: @$x is $x->@* (D108, 3 places, not marked)
# Made by tools/grey-bench.py from bench/grey/xor.pl and the classes of
# examples/grey-matrix.pl: edit those, not this, and run `make grey-bench`.
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';
use experimental 'class';

# bend: grey::static::error's Error class is not ported (Stevan: not
# wanted); the port's own has the one class method the classes call
class Error {
    sub throw ($class, %opts) { die "$opts{message}: $opts{hint}\n" }
}

class Tensor {
    # --------------------------------------------------------------------------
    # Overloads
    # --------------------------------------------------------------------------
    # NOTE: these might get annoying, might wanna remove the,
    # --------------------------------------------------------------------------
    # bend: use overload (...) left out: overloading is cut; the methods add,
    # sub, mul and the rest say each operator

    # --------------------------------------------------------------------------
    # bend: the useful lexical subs are subs of the program, after the class
    # (my sub, D160), called by their whole names here (D178)
    # --------------------------------------------------------------------------

    # --------------------------------------------------------------------------
    # Internal ND Array
    # --------------------------------------------------------------------------

    field $data  :param :reader;
    field $shape :param :reader;

    field @strides :reader;

    ADJUST {
        $data    = $data->get if $data isa Scalar;
        $shape   = [ map { $_ isa Scalar ? $_->get : $_ } $shape->@* ];
        @strides = main::tensor_calculate_strides($shape);
        $data    = main::tensor_allocate_data_array($shape, $data); # unless ref $data eq 'ARRAY';
        Error->throw(
            message => "Invalid data size for Tensor",
            hint => "Expected " . $self->size . " elements, got " . scalar($data->@*)
        ) if scalar $data->@* != $self->size;
    }

    method DUMP {
        return +{
            data    => $data,
            shape   => $shape,
            strides => \@strides,
        }
    }

    # --------------------------------------------------------------------------
    # Access to the internal data array
    # --------------------------------------------------------------------------

    method to_list { return $data->@* }

    method index_data_array ($index) {
        Error->throw(
            message => "Tensor index out of bounds",
            hint => "Index $index is outside valid range [0, " . ($self->size - 1) . "]"
        ) unless ($index >= 0 && $index < $self->size);
        return $data->[ $index ];
    }

    method slice_data_array (@indices) {
        foreach (@indices) {
            Error->throw(
                message => "Tensor index out of bounds",
                hint => "Index $_ is outside valid range [0, " . ($self->size - 1) . "]"
            ) unless ($_ >= 0 && $_ < $self->size);
        }
        return $data->@[ @indices ]
    }

    method map_data_array ($f) {
        # bend: the elements taken into a my first: $f may be any sub a reference
        # can be to, and some change the array a map walks (D77, D163)
        my @items = $data->@*;
        [ map { $f->($_) } @items ]
    }

    method zip_data_arrays ($f, $other) {
        $other = $other->get if $other isa Scalar;

        return [
            map { $f->( $data->[$_], $other ) } 0 .. ($self->size - 1)
        ] if !blessed $other;

        return [
            map { $f->( $data->[$_], $other->data->[$_] ) } 0 .. ($self->size - 1)
        ]
    }

    method reduce_data_array ($f, $initial=undef) {
        # bend: List::Util's reduce (step 18)
        my @list = (($initial // ()), $data->@*);
        my $acc = shift(@list);
        $acc = $f->($acc, $_) foreach @list;
        return $acc;
    }

    # --------------------------------------------------------------------------
    # Rank, Total size and index <-> coords conversions
    # --------------------------------------------------------------------------

    method rank { scalar $shape->@* }
    method size { main::tensor_calculate_size($shape) }

    method index  (@indicies) {
        die "The number of indicies must match the rank got(".(scalar @indicies).") expected(".$self->rank.")" if $self->rank != scalar @indicies; # bend: one line, as it was two (D150)
        return main::tensor_indicies_to_flat(\@indicies, \@strides)
    }

    method dim_index (@indicies) {
        die "The number of indicies must be less than the rank got(".(scalar @indicies).") expected(".$self->rank.")" if $self->rank < scalar @indicies; # bend: one line, as it was two (D150)

        my $dim   = $#indicies;
        my $start = main::tensor_indicies_to_flat(\@indicies, \@strides);
        my $end   = $start + $strides[ $dim ] - 1;

        return ($start .. $end)
    }

    # --------------------------------------------------------------------------
    # Abstract Constructors & Methods
    # --------------------------------------------------------------------------

    sub initialize ($class, $shape, $initial) {
        return $class->new( shape => [ ref $shape ? $shape->@* : $shape ], data => $initial )
    }

    sub construct ($class, $shape, $f) {
        my $rank = scalar $shape->@*;
        my $size = main::tensor_calculate_size($shape);

        my @new = (0) x $size;
        if ($rank == 1) {
            $new[$_] = $f->( $_ ) foreach 0 .. $#new;
        }
        elsif ($rank == 2) {
            my ($rows, $cols) = $shape->@*;
            my $i = 0;
            for (my $x = 0; $x < $rows; $x++) {
                for (my $y = 0; $y < $cols; $y++) {
                    $new[$i++] = $f->( $x, $y )
                }
            }
        }
        else {
            my @strides = reverse main::tensor_calculate_strides($shape);
            foreach my $i ( 0 .. ($size - 1) ) {
                $new[$i] = $f->( map { int($i / $_) } @strides );
            }
        }

        return $class->initialize( $shape, \@new );
    }

    # --------------------------------------------------------------------------
    # Static Constructors
    # --------------------------------------------------------------------------

    sub ones  ($class, $shape) { $class->initialize($shape, 1) }
    sub zeros ($class, $shape) { $class->initialize($shape, 0) }

    sub sequence ($class, $shape, $start) {
        my $size = main::tensor_calculate_size($shape);
        $class->initialize([ $shape->@* ], [ $start .. ($start + ($size - 1)) ]);
    }

    sub random ($class, $shape, $min=0, $max=1) {
        my $size = main::tensor_calculate_size($shape);
        my $range = $max - $min;
        $class->initialize([ ref $shape ? $shape->@* : $shape ], [ map { $min + rand($range) } 1 .. $size ]);
    }

    sub randn ($class, $shape, $mean=0, $stddev=1) {
        # Box-Muller transform for normal distribution
        my $size = main::tensor_calculate_size($shape);
        my @values;
        for (my $i = 0; $i < $size; $i += 2) {
            my $u1 = rand();
            my $u2 = rand();
            my $r = sqrt(-2 * log($u1));
            my $theta = 2 * 3.14159265358979 * $u2;
            push @values, $mean + $stddev * $r * cos($theta);
            push @values, $mean + $stddev * $r * sin($theta) if $i + 1 < $size;
        }
        $class->initialize([ ref $shape ? $shape->@* : $shape ], [ @values[0 .. $size - 1] ]);
    }

    # --------------------------------------------------------------------------
    # Element Access
    # --------------------------------------------------------------------------

    method at (@coords) { $self->index_data_array( $self->index(@coords) ) }

    method dim_at (@coords) { $self->slice_data_array( $self->dim_index(@coords) ) }

    # --------------------------------------------------------------------------
    # Scalar Values
    # --------------------------------------------------------------------------

    method sum  { $self->reduce_data_array(\&main::ops_add, 0) }
    method mean { $self->sum / $self->size }

    method min_value { $self->reduce_data_array(\&main::ops_min) }
    method max_value { $self->reduce_data_array(\&main::ops_max) }

    # --------------------------------------------------------------------------
    # Operations
    # --------------------------------------------------------------------------

    method unary_op ($f) {
        __CLASS__->initialize($shape, $self->map_data_array($f))
    }

    method binary_op ($f, $other) {
        __CLASS__->initialize($shape, $self->zip_data_arrays($f, $other))
    }

    # --------------------------------------------------------------------------
    # In-Place Operations (FAST - no object creation)
    # --------------------------------------------------------------------------

    method add_inplace ($other) {
        # $self += $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] += $other_data->[$i];
            }
        } else {
            # Scalar addition
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] += $other;
            }
        }
        return $self;
    }

    method sub_inplace ($other) {
        # $self -= $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] -= $other_data->[$i];
            }
        } else {
            # Scalar subtraction
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] -= $other;
            }
        }
        return $self;
    }

    method mul_inplace ($other) {
        # $self *= $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] *= $other_data->[$i];
            }
        } else {
            # Scalar multiplication
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] *= $other;
            }
        }
        return $self;
    }

    method div_inplace ($other) {
        # $self /= $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] /= $other_data->[$i];
            }
        } else {
            # Scalar division
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] /= $other;
            }
        }
        return $self;
    }

    ## -------------------------------------------------------------------------
    ## Math operations
    ## -------------------------------------------------------------------------

    # unary
    method neg  { $self->unary_op(\&main::ops_neg) }
    method abs  { $self->unary_op(\&main::ops_abs) }
    method exp  { $self->unary_op(\&main::ops_exp) }
    method log  { $self->unary_op(\&main::ops_log) }
    method sqrt { $self->unary_op(\&main::ops_sqrt) }

    # binary
    method add ($other) { $self->binary_op(\&main::ops_add, $other) }
    method sub ($other) { $self->binary_op(\&main::ops_sub, $other) }
    method mul ($other) { $self->binary_op(\&main::ops_mul, $other) }
    method div ($other) { $self->binary_op(\&main::ops_div, $other) }
    method mod ($other) { $self->binary_op(\&main::ops_mod, $other) }
    method pow ($other) { $self->binary_op(\&main::ops_pow, $other) }

    ## -------------------------------------------------------------------------
    ## Comparison Operations
    ## -------------------------------------------------------------------------

    # binary
    method eq  ($other) { $self->binary_op(\&main::ops_eq,  $other) }
    method ne  ($other) { $self->binary_op(\&main::ops_ne,  $other) }
    method lt  ($other) { $self->binary_op(\&main::ops_lt,  $other) }
    method le  ($other) { $self->binary_op(\&main::ops_le,  $other) }
    method gt  ($other) { $self->binary_op(\&main::ops_gt,  $other) }
    method ge  ($other) { $self->binary_op(\&main::ops_ge,  $other) }
    method cmp ($other) { $self->binary_op(\&main::ops_cmp, $other) }

    ## -------------------------------------------------------------------------
    ## Logical Operations
    ## -------------------------------------------------------------------------

    method not { $self->unary_op(\&main::ops_not) }
    method and ($other) { $self->binary_op(\&main::ops_and, $other) }
    method or  ($other) { $self->binary_op(\&main::ops_or, $other)  }

    ## -------------------------------------------------------------------------
    ## Numerical Operations
    ## -------------------------------------------------------------------------

    # unary
    method trunc { $self->unary_op(\&main::ops_trunc) }
    method fract { $self->unary_op(\&main::ops_fract) }

    method round_down { $self->unary_op(\&main::ops_round_down) }
    method round_up   { $self->unary_op(\&main::ops_round_up) }

    method clamp ($min, $max) {
        $self->unary_op(sub ($n) { main::ops_clamp($min, $max, $n) })
    }

    # binary
    method min ($other) { $self->binary_op(\&main::ops_min, $other) }
    method max ($other) { $self->binary_op(\&main::ops_max, $other) }

    ## -------------------------------------------------------------------------
    ## Activation Functions
    ## -------------------------------------------------------------------------

    method sigmoid {
        # sigmoid(x) = 1 / (1 + exp(-x))
        my $one = __CLASS__->ones($self->shape);
        return $one->div($one->add($self->neg->exp));
    }

    method relu {
        # ReLU(x) = max(0, x)
        return $self->max(0);
    }

    method tanh {
        # tanh(x) = (exp(x) - exp(-x)) / (exp(x) + exp(-x))
        my $exp_pos = $self->exp;
        my $exp_neg = $self->neg->exp;
        return $exp_pos->sub($exp_neg)->div($exp_pos->add($exp_neg));
    }

    method softmax {
        # softmax(x) = exp(x) / sum(exp(x))
        # Subtract max for numerical stability
        my $x_shifted = $self->sub($self->max_value);
        my $exp_x = $x_shifted->exp;
        return $exp_x->div($exp_x->sum);
    }

    ## -------------------------------------------------------------------------

    method to_string {
        my @to_draw = @strides;
        my $stride  = pop @to_draw;
        my $step    = pop @to_draw;

        unshift @to_draw => scalar $data->@*;

        say "rank    : ", $self->rank;
        say "shape   : ", join ', ' => $shape->@*;
        say "strides : ", join ', ' => @strides;
        #say "to_draw : ", join ', ' => @to_draw;
        if (defined $step) {
            say "stride  : ${stride}";
            say "step    : ${step}";
        }

        my @out;
        if ($self->rank == 1) {
            @out = '[ '.join(' ', map { sprintf('%3s', $_) } $data->@*).' ]';
        }
        else {
            for (my $i = 0; $i < scalar $data->@*; $i += $step ) {
                push @out => join '' =>
                    (map {
                        ($i == 0)
                            ? '╭─'
                        : (($i + $step) >= scalar $data->@*)
                            ? '╰─'
                        : ($i % $_) == 0
                            ? '╭─'
                        : (($i + $step) % $_)
                            ? '│ '
                            : '╰─';
                    } @to_draw),
                    '[ '.join(' ', map { sprintf('%3s', $_) } $data->@[ $i .. ($i + ($step - 1)) ]).' ]'
                    #' = ('.(join ', ' => $i .. ($i + $stride)).') : step='.$to_draw[-1];
            }
        }

        return join "\n" => @out;
    }
}




class Scalar :isa(Tensor) {
    # bend: use overload ('0+' => 'get', 'bool' => ...) left out: overloading
    # is cut, and ->get says it

    sub initialize ($class, @args) {
        my ($shape, $value) = @args == 1 ? ([1], $args[0]) : @args;
        return $class->new(shape => $shape, data => $value);
    }

    method rank { 0 }

    method get { $self->data->[0] }

    method to_string { sprintf '(%d)' => $self->get }
}


class Vector :isa(Tensor) {
    # --------------------------------------------------------------------------
    # Vector specific methods
    # --------------------------------------------------------------------------

    method index_of ($value) {
        my $i = 0;
        while ($i < $self->size) {
            return $i if $self->at( $i ) == $value;
            $i++;
        }
        return -1;
    }

    # --------------------------------------------------------------------------
    # Static Constructors
    # --------------------------------------------------------------------------

    # bend: the parameters $a and $b renamed (D55)
    sub concat ($class, $v1, $v2) {
        return $class->initialize(($v1->size + $v2->size), [ $v1->to_list, $v2->to_list ])
    }

    # --------------------------------------------------------------------------
    # Matrix multiplication
    # --------------------------------------------------------------------------

    method matrix_multiply ($other) {
        # OPTIMIZED: Direct array manipulation
        # Vector (n) × Matrix (n×p) = Vector (p)
        my $n = $self->size;
        my $p = $other->cols;

        my $vec_data = $self->data;
        my $mat_data = $other->data;

        my @result;

        # For each output element (column in matrix)
        for (my $j = 0; $j < $p; $j++) {
            my $sum = 0;
            # Dot product of vector with column j of matrix
            for (my $i = 0; $i < $n; $i++) {
                # Matrix is row-major: M[i,j] = mat_data[i * p + j]
                $sum += $vec_data->[$i] * $mat_data->[$i * $p + $j];
            }
            push @result, $sum;
        }

        return Vector->initialize($p, \@result);
    }

    # --------------------------------------------------------------------------
    # Reductions (scalar results)
    # --------------------------------------------------------------------------

    method min_value { $self->reduce_data_array(\&main::ops_min) }
    method max_value { $self->reduce_data_array(\&main::ops_max) }

    method dot_product ($other) {
        my $i = 0;
        return $self->reduce_data_array(sub ($acc, $x) { $acc + ($x * $other->at($i++)) }, 0)
    }

    # --------------------------------------------------------------------------

    method to_string (@) { return '<' . join(' ', $self->to_list) . '>' }
}


class Matrix :isa(Tensor) {
    # --------------------------------------------------------------------------
    # Accessors
    # --------------------------------------------------------------------------

    method rows { $self->shape->[0] }
    method cols { $self->shape->[1] }

    method height { $self->rows - 1 }
    method width  { $self->cols - 1 }

    # --------------------------------------------------------------------------
    # Static Constructors
    # --------------------------------------------------------------------------

    # Building from others _____________________________________________________

    # bend: the parameters $a and $b renamed (D55)
    sub concat ($class, $m1, $m2) {
        die "Rows must be equal to concat (".($m1->rows).") != (".($m1->rows).")" unless $m1->rows == $m2->rows; # bend: one line, as it was two (D150)
        my @shape = ($m1->rows, $m1->cols + $m2->cols);
        return $class->construct(
            \@shape,
            sub ($x, $y) {
                ($y < $m1->cols) ? $m1->at($x, $y) : $m2->at($x, ($y - $m1->cols));
            }
        )
    }

    # bend: the parameters $a and $b renamed (D55)
    sub stack ($class, $m1, $m2) {
        die "Cols must be equal to stack (".($m1->cols).") != (".($m1->cols).")" unless $m1->cols == $m2->cols; # bend: one line, as it was two (D150)
        my @shape = ($m1->rows + $m2->rows, $m1->cols);
        return $class->construct(
            \@shape,
            sub ($x, $y) {
                ($x < $m1->rows) ? $m1->at($x, $y) : $m2->at(($x - $m1->rows), $y);
            }
        )
    }

    # Misc. Matrix Types _______________________________________________________

    sub square ($class, $size, $initial=0) {
        $class->initialize([ $size, $size ], $initial)
    }

    # bend: the list of the map in eye in brackets, a comma in its block (D113)
    sub eye ($class, $size) {
        return $class->initialize(
            [ $size, $size ],
            [ map { ((0) x ($_ - 1), 1, (0) x ($size - $_)) } 1 .. $size ]
        )
    }

    sub diagonal ($class, $vector) {
        my $size = $vector->size;

        my @new = (0) x ($size * $size);
        for (my $x = 0; $x < $size; $x++) {
            $new[$x * $size + $x] = $vector->at($x);
        }

        return $class->initialize( [ $size, $size ], \@new );
    }

    # --------------------------------------------------------------------------
    # Index calculators
    # --------------------------------------------------------------------------

    method row_indices ($x) {
        die "Coord out of bounds x(${x})" if $x > $self->height;
        return $self->index( $x, 0 ) .. $self->index( $x, $self->width )
    }

    method col_indices ($y) {
        die "Coord out of bounds x(${y})" if $y > $self->width;
        return map { $self->index( $_, $y ) } 0 .. $self->height;
    }

    # --------------------------------------------------------------------------
    # Accessing Elements & Groups of Elements
    # --------------------------------------------------------------------------

    method row_at ($x) { $self->slice_data_array( $self->row_indices($x) ) }
    method col_at ($y) { $self->slice_data_array( $self->col_indices($y) ) }

    # TODO:
    # - some way of accessing the main diagonal
    #   - or with an offset
    # - getting a random rectangle
    # - getting a quadrant

    # --------------------------------------------------------------------------
    # Accessing Row/Col as Vectors
    # --------------------------------------------------------------------------

    method row_vector_at ($x) {
        return Vector->initialize($self->cols, [ $self->row_at($x) ]);
    }

    method col_vector_at ($y) {
        return Vector->initialize($self->rows, [ $self->col_at($y) ]);
    }

    # --------------------------------------------------------------------------
    # Moving elements
    # --------------------------------------------------------------------------

    # API IDEA:
    # The $wrap arg default is false, but if true, the
    # - shift_cols( $by, $wrap ) where $by is + (go right), and - (go left)
    # - shift_rows( $by, $wrap ) where $by is + (go down), and - (go up)
    # - shift( $by, $direction ) where $dir = N,S,E,W along with NE, NW, etc.

    # rename to shift_cols
    method shift_horz ($by) {
        $by = -$by;

        return __CLASS__->construct(
            [ $self->shape->@* ],
            sub ($x, $y) {
                return ($self->slice_data_array( $x * $self->cols + ($y + $by) ))[0] # bend: a slice where one value is wanted (D18)
                    if ($y + $by) >= 0 && $y < ($self->cols - $by);
                return 0;
            }
        )
    }

    # TODO:
    # - add shift_vert
    # - or add shift( $dir, $by ) where $dir = N,S,E,W along with NE, NW, etc.
    #      - could represent the entire shift with a 3x3

    # FIXME: this is a poor name, fix it ...
    method copy_row ($from, $to) {
        return __CLASS__->construct(
            [ $self->shape->@* ],
            sub ($x, $y) {
                return $self->at($from, $y) if $x == $to;
                return $self->at($x, $y);
            }
        )
    }

    # TODO:
    # - copy_column
    # - probably some others, can't think of any specific ones atm.

    # --------------------------------------------------------------------------
    # Matrix Transpose
    # --------------------------------------------------------------------------

    method transpose {
        # OPTIMIZED: Direct array manipulation
        my $rows = $self->rows;
        my $cols = $self->cols;

        my $data = $self->data;
        my @result;

        # Transpose: result[j,i] = original[i,j]
        for (my $j = 0; $j < $cols; $j++) {
            for (my $i = 0; $i < $rows; $i++) {
                # Original[i,j] in row-major = data[i * cols + j]
                $result[$j * $rows + $i] = $data->[$i * $cols + $j];
            }
        }

        return __CLASS__->initialize([$cols, $rows], \@result);
    }

    # --------------------------------------------------------------------------
    # Matrix Multiplication
    # --------------------------------------------------------------------------

    method matrix_multiply ($other) {
        # Matrix × Vector: Matrix (m×n) × Vector (n) = Vector (m)
        # OPTIMIZED: Direct array manipulation
        if ($other isa Vector) {
            my $rows = $self->rows;
            my $cols = $self->cols;

            my $mat_data = $self->data;
            my $vec_data = $other->data;

            my @result;

            for (my $r = 0; $r < $rows; $r++) {
                my $sum = 0;
                my $row_start = $r * $cols;
                for (my $c = 0; $c < $cols; $c++) {
                    $sum += $mat_data->[$row_start + $c] * $vec_data->[$c];
                }
                push @result, $sum;
            }

            return Vector->initialize($rows, \@result);
        }

        # Matrix × Matrix: Matrix (m×n) × Matrix (n×p) = Matrix (m×p)
        # OPTIMIZED: Direct array manipulation
        my $m = $self->rows;
        my $n = $self->cols;
        my $p = $other->cols;

        my $a_data = $self->data;
        my $b_data = $other->data;

        my @result;

        for (my $i = 0; $i < $m; $i++) {
            for (my $j = 0; $j < $p; $j++) {
                my $sum = 0;
                my $a_row_start = $i * $n;
                for (my $k = 0; $k < $n; $k++) {
                    # A[i,k] * B[k,j]
                    $sum += $a_data->[$a_row_start + $k] * $b_data->[$k * $p + $j];
                }
                push @result, $sum;
            }
        }

        return __CLASS__->initialize([$m, $p], \@result);
    }

    # --------------------------------------------------------------------------
    # Specialized version of Tensor's binary_op to handle the edge case
    # --------------------------------------------------------------------------

    method binary_op ($f, $other) {
        # FIXME: do this better, is it really a special case?
        return __CLASS__->construct(
            [ $self->shape->@* ],
            sub ($x, $y) { $f->( $self->at($x, $y), $other->at($y) ) }
        ) if $other isa Vector;

        # Call parent's binary_op from Tensor class
        return $self->SUPER::binary_op($f, $other); # bend: Tensor::binary_op($self, ...) (T411)
    }

    # --------------------------------------------------------------------------

    method to_string (@) {
        my @out;
        for (my $x = 0; $x < $self->rows; $x++) {
            push @out =>
                join ' ' =>
                    map { sprintf('%3s', $_) }
                        $self->slice_data_array( $self->row_indices( $x ) );
        }
        return join "\n" => @out;
    }
}

# The lexical subs of Tensor.
sub tensor_calculate_size ($shape) {
    return $shape unless ref $shape;
    my $size = 1;               # bend: reduce { $a * $b } 1, @$shape (step 18)
    $size *= $_ foreach $shape->@*;
    return $size;
}

sub tensor_calculate_strides ($shape) {
    return $shape unless ref $shape;
    my @strides;
    my $stride = 1;
    for (my $i = $shape->@* - 1; $i >= 0; $i-- ) {
        $strides[$i] = $stride;
        $stride *= $shape->[$i];
    }
    return @strides;
}

sub tensor_allocate_data_array ($shape, $initial) {
    # we want to own this, always
    return [ $initial->@* ] if ref $initial eq 'ARRAY';
    return [ ($initial) x tensor_calculate_size($shape) ]
}

sub tensor_indicies_to_flat ($indicies, $strides) {
    my $flat = 0;               # bend: reduce { $a + $b * $strides->[ $dim++ ] } 0, @$indicies
    my $dim = 0;
    $flat += $_ * $strides->[ $dim++ ] foreach $indicies->@*;
    return $flat;
}

# bend: package Tensor::Ops { sub add ... } (package, step 18): subs of the
# program, each ops_NAME, passed as \&main::ops_NAME
## -------------------------------------------------------------------------
## Math operations
## -------------------------------------------------------------------------

# unary
sub ops_neg ($n)     { -$n }
sub ops_abs ($n)     { abs($n) }
sub ops_exp ($n)     { exp($n) }
sub ops_log ($n)     { log($n) }
sub ops_sqrt ($n)    { sqrt($n) }

# binary
sub ops_add ($n, $m) { $n + $m }
sub ops_sub ($n, $m) { $n - $m }
sub ops_mul ($n, $m) { $n * $m }
sub ops_div ($n, $m) { $n / $m }
sub ops_mod ($n, $m) { $n % $m }
sub ops_pow ($n, $m) { $n ** $m }

## -------------------------------------------------------------------------
## Comparison Operations
## -------------------------------------------------------------------------

# binary
sub ops_eq  ($n, $m) { $n == $m ? 1 : 0 }
sub ops_ne  ($n, $m) { $n != $m ? 1 : 0 }
sub ops_lt  ($n, $m) { $n <  $m ? 1 : 0 }
sub ops_le  ($n, $m) { $n <= $m ? 1 : 0 }
sub ops_gt  ($n, $m) { $n >  $m ? 1 : 0 }
sub ops_ge  ($n, $m) { $n >= $m ? 1 : 0 }

# binary
sub ops_cmp ($n, $m) { $n <=> $m }

## -------------------------------------------------------------------------
## Logical Operations
## -------------------------------------------------------------------------

sub ops_not ($n) { !$n ? 1 : 0 }
sub ops_and ($n, $m) { $n && $m ? 1 : 0 }
sub ops_or  ($n, $m) { $n || $m ? 1 : 0 }

## -------------------------------------------------------------------------
## Numerical Operations
## -------------------------------------------------------------------------

# unary
sub ops_trunc ($n) { int($n) }
sub ops_fract ($n) { int($n) - $n }

sub ops_round_down ($n) { my $i = int($n); return $i > $n ? $i - 1 : $i } # bend: POSIX floor (22d)
sub ops_round_up   ($n) { my $i = int($n); return $i < $n ? $i + 1 : $i } # bend: POSIX ceil (22d)

# binary
sub ops_min ($n, $m) { $n < $m ? $n : $m }
sub ops_max ($n, $m) { $n > $m ? $n : $m }

# ternary
sub ops_clamp ($min, $max, $n) { ops_max($min, ops_min($n, $max)) }


# ---- p5-matrix-utils examples/xor_training.pl
class NeuralNetwork {
    # Network parameters
    field $W1 :reader;  # Weights layer 1
    field $b1 :reader;  # Bias layer 1
    field $W2 :reader;  # Weights layer 2
    field $b2 :reader;  # Bias layer 2

    # Hyperparameters
    field $learning_rate :param = 0.1;
    field $input_size    :param;
    field $hidden_size   :param;
    field $output_size   :param;

    # Training history
    field @loss_history;
    field @accuracy_history;

    ADJUST {
        say "Initializing Neural Network...";
        say "  Input size: $input_size";
        say "  Hidden size: $hidden_size";
        say "  Output size: $output_size";
        say "  Learning rate: $learning_rate";

        # Xavier/Glorot initialization
        my $w1_scale = sqrt(2.0 / $input_size);
        my $w2_scale = sqrt(2.0 / $hidden_size);

        $W1 = Matrix->randn([$input_size, $hidden_size], 0, $w1_scale);
        $b1 = Vector->zeros([$hidden_size]);
        $W2 = Matrix->randn([$hidden_size, $output_size], 0, $w2_scale);
        $b2 = Vector->zeros([$output_size]);

        @loss_history = ();
        @accuracy_history = ();
    }

    method forward ($X) {
        # Forward pass through the network
        # Returns ($Z1, $A1, $Z2, $A2) for use in backprop

        # Layer 1: Linear + ReLU
        my $Z1 = $X->matrix_multiply($W1);

        # Add bias (manual broadcasting)
        for my $i (0 .. $hidden_size - 1) {
            $Z1->data->[$i] += $b1->at($i);
        }

        my $A1 = $Z1->relu;  # ReLU activation

        # Layer 2: Linear + Softmax
        my $Z2 = $A1->matrix_multiply($W2);

        # Add bias (manual broadcasting)
        for my $i (0 .. $output_size - 1) {
            $Z2->data->[$i] += $b2->at($i);
        }

        my $A2 = $Z2->softmax;  # Softmax activation

        return ($Z1, $A1, $Z2, $A2);
    }

    method backward ($X, $y_true, $Z1, $A1, $Z2, $A2) {
        # Backpropagation to compute gradients

        # Output layer gradients
        # For softmax + cross-entropy, derivative simplifies to: y_pred - y_true
        my $dZ2 = $A2->sub($y_true);

        # Gradients for W2 and b2
        # dW2 = A1^T * dZ2
        my $A1_as_matrix = Matrix->initialize([1, $hidden_size], [$A1->to_list]);
        my $dZ2_as_matrix = Matrix->initialize([1, $output_size], [$dZ2->to_list]);
        my $dW2 = $A1_as_matrix->transpose->matrix_multiply($dZ2_as_matrix);
        my $db2 = $dZ2;  # Sum over batch (but batch=1 for now)

        # Hidden layer gradients
        # dA1 = dZ2 * W2^T
        my $dA1 = $dZ2->matrix_multiply($W2->transpose);

        # ReLU derivative: gradient flows only where Z1 > 0
        # dZ1 = dA1 * (Z1 > 0)
        my $relu_mask = $Z1->gt(0);  # 1 where Z1 > 0, 0 elsewhere
        my $dZ1 = $dA1->mul($relu_mask);

        # Gradients for W1 and b1
        # dW1 = X^T * dZ1
        my $X_as_matrix = Matrix->initialize([1, $input_size], [$X->to_list]);
        my $dZ1_as_matrix = Matrix->initialize([1, $hidden_size], [$dZ1->to_list]);
        my $dW1 = $X_as_matrix->transpose->matrix_multiply($dZ1_as_matrix);
        my $db1 = $dZ1;  # Sum over batch

        return ($dW1, $db1, $dW2, $db2);
    }

    method update_weights ($dW1, $db1, $dW2, $db2) {
        # Gradient descent weight update
        # W = W - learning_rate * dW

        # Update W1
        my $W1_update = $dW1->mul($learning_rate);
        $W1 = $W1->sub($W1_update);

        # Update b1
        my $b1_update = $db1->mul($learning_rate);
        $b1 = $b1->sub($b1_update);

        # Update W2
        my $W2_update = $dW2->mul($learning_rate);
        $W2 = $W2->sub($W2_update);

        # Update b2
        my $b2_update = $db2->mul($learning_rate);
        $b2 = $b2->sub($b2_update);
    }

    method compute_loss ($predictions, $targets) {
        # Cross-entropy loss: -sum(y_true * log(y_pred))
        my $epsilon = 1e-7;  # Prevent log(0)

        # Clip predictions to prevent numerical issues
        my $clipped = $predictions->max($epsilon);
        my $clipped_upper = $clipped->min(1 - $epsilon);

        # Element-wise: targets * log(predictions)
        my $log_pred = $clipped_upper->log;
        my $product = $targets->mul($log_pred);

        # Negative sum
        return -$product->sum;
    }

    method train ($X_train, $y_train, $epochs, $verbose=1) {
        my $num_samples = scalar $X_train->@*;

        say "\nStarting training for $epochs epochs...";
        say "=" x 60;

        for my $epoch (1 .. $epochs) {
            my $total_loss = 0;
            my $correct = 0;

            # Train on each sample
            for my $i (0 .. $num_samples - 1) {
                my $X = $X_train->[$i];
                my $y_true = $y_train->[$i];

                # Forward pass
                my ($Z1, $A1, $Z2, $A2) = $self->forward($X);

                # Compute loss
                my $loss = $self->compute_loss($A2, $y_true);
                $total_loss += $loss;

                # Check if prediction is correct
                my $pred_class = $self->predict_class($A2);
                my $true_class = $self->vector_to_class($y_true);
                $correct++ if $pred_class == $true_class;

                # Backward pass
                my ($dW1, $db1, $dW2, $db2) =
                    $self->backward($X, $y_true, $Z1, $A1, $Z2, $A2);

                # Update weights
                $self->update_weights($dW1, $db1, $dW2, $db2);
            }

            # Compute epoch metrics
            my $avg_loss = $total_loss / $num_samples;
            my $accuracy = $correct / $num_samples;

            push @loss_history, $avg_loss;
            push @accuracy_history, $accuracy;

            # Print progress
            if ($verbose && ($epoch % 100 == 0 || $epoch == 1 || $epoch == $epochs)) {
                printf "Epoch %4d: Loss = %.4f, Accuracy = %.2f%%\n",
                    $epoch, $avg_loss, $accuracy * 100;
            }
        }

        say "=" x 60;
        say "Training complete!";
    }

    method predict_class ($output_vector) {
        # Find the index of maximum probability
        my $max_idx = 0;
        my $max_val = $output_vector->at(0);
        for my $i (1 .. $output_size - 1) {
            if ($output_vector->at($i) > $max_val) {
                $max_val = $output_vector->at($i);
                $max_idx = $i;
            }
        }
        return $max_idx;
    }

    method vector_to_class ($one_hot_vector) {
        # Convert one-hot encoding to class index
        return $self->predict_class($one_hot_vector);
    }

    method evaluate ($X_test, $y_test) {
        my $num_samples = scalar $X_test->@*;
        my $correct = 0;

        say "\nEvaluating on $num_samples samples...";

        for my $i (0 .. $num_samples - 1) {
            my ($Z1, $A1, $Z2, $A2) = $self->forward($X_test->[$i]);
            my $pred_class = $self->predict_class($A2);
            my $true_class = $self->vector_to_class($y_test->[$i]);

            if ($pred_class == $true_class) {
                $correct++;
            }

            # Print individual predictions
            printf "  Sample %d: Predicted=%d, Actual=%d %s\n",
                $i, $pred_class, $true_class,
                ($pred_class == $true_class ? "✓" : "✗");
        }

        my $accuracy = $correct / $num_samples;
        printf "\nFinal Accuracy: %.2f%% (%d/%d correct)\n",
            $accuracy * 100, $correct, $num_samples;

        return $accuracy;
    }

    method get_history {
        return (\@loss_history, \@accuracy_history);
    }
}

# =============================================================================
# XOR Training Example
# =============================================================================

# bend: the epochs, 2000, are the size; rand is seeded, so that perl and the
# language start from the same weights (both are drand48)
my $epochs = 0 + (shift(@ARGV) // 100);
srand(42);

say "=" x 60;
say "XOR Neural Network Training";
say "=" x 60;

say "\nXOR Problem:";
say "  0 XOR 0 = 0";
say "  0 XOR 1 = 1";
say "  1 XOR 0 = 1";
say "  1 XOR 1 = 0";
say "\nThis is a non-linearly separable problem that requires a hidden layer.";

# XOR training data (2 inputs, 2 outputs with one-hot encoding)
my @X_train = (
    Vector->initialize(2, [0, 0]),
    Vector->initialize(2, [0, 1]),
    Vector->initialize(2, [1, 0]),
    Vector->initialize(2, [1, 1]),
);

# One-hot encoded labels: [1,0] for 0, [0,1] for 1
my @y_train = (
    Vector->initialize(2, [1, 0]),  # 0 XOR 0 = 0
    Vector->initialize(2, [0, 1]),  # 0 XOR 1 = 1
    Vector->initialize(2, [0, 1]),  # 1 XOR 0 = 1
    Vector->initialize(2, [1, 0]),  # 1 XOR 1 = 0
);

# Create network: 2 inputs → 4 hidden → 2 outputs
my $network = NeuralNetwork->new(
    input_size => 2,
    hidden_size => 4,
    output_size => 2,
    learning_rate => 0.5,
);

# Train the network
$network->train(\@X_train, \@y_train, $epochs, 1);

# Evaluate on training set (should be 100% accurate)
say "\n" . "=" x 60;
say "Evaluation";
say "=" x 60;

my $accuracy = $network->evaluate(\@X_train, \@y_train);

# Show learning curves
my ($loss_history, $accuracy_history) = $network->get_history;

say "\n" . "=" x 60;
say "Learning Curves (Sample)";
say "=" x 60;

say "\nEpoch    Loss    Accuracy";
say "-" x 30;
for my $i (0, 99, 199, 499, 999, 1499, 1999) {
    if ($i < scalar $loss_history->@*) {
        printf "%5d  %.4f   %.2f%%\n",
            $i + 1,
            $loss_history->[$i],
            $accuracy_history->[$i] * 100;
    }
}

if ($accuracy >= 1.0) {
    say "\n" . "🎉 SUCCESS! Network learned XOR perfectly!";
} elsif ($accuracy >= 0.75) {
    say "\n" . "✓ Network learned XOR (may need more epochs for 100%)";
} else {
    say "\n" . "⚠ Network struggled - try different hyperparameters";
}
