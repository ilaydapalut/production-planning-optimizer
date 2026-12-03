"""Integer product-mix optimization using SciPy/HiGHS."""
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint


def optimize(profits, usage, capacities, demand=None):
    p = np.asarray(profits, dtype=float)
    a = np.asarray(usage, dtype=float)
    b = np.asarray(capacities, dtype=float)
    if p.ndim != 1 or not len(p) or b.ndim != 1 or a.shape != (len(b), len(p)):
        raise ValueError('Invalid dimensions')
    if not all(np.isfinite(v).all() for v in (p,a,b)) or (a<0).any() or (b<0).any():
        raise ValueError('Inputs must be finite; resources must be nonnegative')
    upper = np.full(len(p), np.inf) if demand is None else np.asarray(demand,dtype=float)
    if upper.shape != p.shape or np.isnan(upper).any() or (upper<0).any():
        raise ValueError('Invalid demand limits')
    res = milp(-p, integrality=np.ones(len(p)), bounds=Bounds(np.zeros(len(p)),upper), constraints=LinearConstraint(a, -np.inf, b))
    if not res.success:
        raise RuntimeError(res.message)
    x = np.rint(res.x).astype(int)
    used = a @ x
    return {'quantities':x, 'profit':float(p@x), 'used':used, 'slack':b-used}
