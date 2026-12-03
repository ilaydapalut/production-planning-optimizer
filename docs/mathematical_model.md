# Mathematical model

Let x_i denote integer product quantities, p_i contribution margin (TRY/unit), a_ji resource consumption per unit, b_j capacity, and d_i maximum demand.

Maximize Z = sum_i p_i x_i subject to sum_i a_ji x_i <= b_j and 0 <= x_i <= d_i, with integer x_i. SciPy minimizes -Z using HiGHS.

## Synthetic case and proof

Z = 120x_A + 180x_B + 250x_C.

- Machine: 2x_A + 3x_B + 5x_C <= 160
- Labor: x_A + 2x_B + 2x_C <= 100
- Material: 3x_A + 4x_B + 6x_C <= 240
- Each product demand is at most 100 units.

All products earn at most TRY 60 per machine hour, so Z <= 160 * 60 = 9600. Plan (20,40,0) attains this bound, with consumption (160,100,220). Plan (80,0,0) also attains it, with consumption (160,80,240). A solver can return either or another optimum.

## Reference and comparison

The greedy policy allocates profitable products in input order, with feasibility enforced. A user may instead specify any feasible integer plan. Delta = optimized contribution - reference contribution. Relative improvement is defined only for positive reference profit. The manual plan (20,20,8) earns 8000, giving a 20% increase to 9600.

## Sensitivity and scenarios

Change one capacity by +/- a chosen percentage, hold other inputs fixed, and re-solve the MILP. Profit difference is a finite counterfactual, not a shadow price. A capacity at zero remains zero for percentage changes. In the scenario table, vary all capacities together or all demand limits together. Fractional demand is rounded down to whole units. Scenarios are deterministic and do not represent probabilities or forecasts.

Slack = capacity - used. Utilization = used / capacity where capacity > 0; zero-capacity utilization is reported as zero by convention.

## Scope

Synthetic baseline dataset; single-period deterministic product mix with constant contribution margins and resource consumption. No scheduling, fixed setup costs, inventory dynamics or uncertainty modeling.
