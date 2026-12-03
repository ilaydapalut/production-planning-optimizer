# Mathematical model

## Single-period integer product mix

Let x_i be the number of units of product i, p_i its unit contribution margin (TRY/unit), a_ji the consumption of resource j per unit of product i, b_j the available capacity of resource j, and d_i the maximum demand.

- Maximize Z = sum_i p_i x_i
- Subject to sum_i a_ji x_i <= b_j for each resource j.
- 0 <= x_i <= d_i, with x_i integer.

SciPy minimizes an objective, so the implementation passes -p to its MILP solver (HiGHS).

## Synthetic case

Maximize Z = 120x_A + 180x_B + 250x_C.

- Machine hours: 2x_A + 3x_B + 5x_C <= 160
- Labor hours: x_A + 2x_B + 2x_C <= 100
- Material kg: 3x_A + 4x_B + 6x_C <= 240
- Each product has a maximum demand of 100 units.

The feasible plan (20, 40, 0) earns TRY 9,600. Optimality follows because every product has a contribution margin of at most TRY 60 per machine hour, implying an upper bound of 160 * 60 = TRY 9,600. The plan attains this bound. Resource consumption is 160 machine hours, 100 labor hours and 220 kg of material. Other optimal solutions may exist.

## Interpretation

Slack is capacity minus consumption. Zero slack indicates a binding resource constraint, but does not by itself prove that increasing its capacity will improve profit.

The model assumes one planning period, known demand and capacities, linear costs and resource use, and no setup or sequencing decisions. The data is synthetic and results do not represent measured factory performance.
