"""DEPRECATED legacy float engine (HiGHS + tolerance). Use precisiontrap.gold for scored items: exact, certified."""
"""Gold identification engine for linear evidence systems.
Evidence: variable boxes, linear equalities/inequalities (exact Fractions). Target: linear functional t.x, or ratio num/den.
Classes: POINT, BOUNDED, UNBOUNDED, INFEASIBLE.
Bounds come from SciPy HiGHS LP. They are NOT certified by the solver; each finite endpoint is paired with a
witness vertex re-checked EXACTLY in rationals (`witness_ok`). A ratio is solved by Charnes-Cooper when den>0 on X.
Identified set of a linear functional over a convex polytope is an interval (connected); interval-hull vs set
distinction matters for non-convex evidence (not in this release)."""
from dataclasses import dataclass, field
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog

@dataclass
class System:
    names: list
    lo: dict = field(default_factory=dict)      # name -> Fraction or None
    hi: dict = field(default_factory=dict)
    eq: list = field(default_factory=list)      # (coef dict, rhs)
    le: list = field(default_factory=list)      # (coef dict, rhs): coef.x <= rhs
    def idx(self): return {n: i for i, n in enumerate(self.names)}

def _mats(S):
    ix = S.idx(); n = len(S.names)
    row = lambda c: np.array([float(c.get(k, 0)) for k in S.names])
    Aeq = np.array([row(c) for c, _ in S.eq]) if S.eq else None
    beq = np.array([float(r) for _, r in S.eq]) if S.eq else None
    Aub = np.array([row(c) for c, _ in S.le]) if S.le else None
    bub = np.array([float(r) for _, r in S.le]) if S.le else None
    bnds = [(None if S.lo.get(k) is None else float(S.lo[k]), None if S.hi.get(k) is None else float(S.hi[k])) for k in S.names]
    return Aeq, beq, Aub, bub, bnds

def _exact_ok(S, x, tol=F(1, 10**7)):
    x = {k: F(v).limit_denominator(10**6) for k, v in zip(S.names, x)}
    for k, v in x.items():
        if S.lo.get(k) is not None and v < S.lo[k] - tol: return False
        if S.hi.get(k) is not None and v > S.hi[k] + tol: return False
    dot = lambda c: sum(F(a) * x[k] for k, a in c.items())
    return all(abs(dot(c) - F(r)) <= tol for c, r in S.eq) and all(dot(c) <= F(r) + tol for c, r in S.le)

def _opt(S, c, sense):
    Aeq, beq, Aub, bub, b = _mats(S)
    r = linprog(sense * np.asarray(c, float), A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=b, method="highs")
    return r

def identify(S, target, tol=1e-7):
    c = [float(target.get(k, 0)) for k in S.names]
    lo_r, hi_r = _opt(S, c, 1), _opt(S, c, -1)
    if lo_r.status == 2 or hi_r.status == 2: return dict(cls="INFEASIBLE", lo=None, hi=None, witness_ok=None)
    lo = -np.inf if lo_r.status == 3 else lo_r.fun
    hi = np.inf if hi_r.status == 3 else -hi_r.fun
    if not (np.isfinite(lo) and np.isfinite(hi)):
        return dict(cls="UNBOUNDED", lo=lo, hi=hi, witness_ok=None)
    ok = _exact_ok(S, lo_r.x) and _exact_ok(S, hi_r.x)
    return dict(cls="POINT" if hi - lo <= tol else "BOUNDED", lo=lo, hi=hi, witness_ok=ok)

def identify_ratio(S, num, den, tol=1e-7):
    """Charnes-Cooper: y = t*x, t = 1/(den.x) with den.x > 0 assumed on X (checked via LP min den.x > 0)."""
    dn = [float(den.get(k, 0)) for k in S.names]
    m = _opt(S, dn, 1)
    if m.status == 2: return dict(cls="INFEASIBLE", lo=None, hi=None)
    if m.status == 3 or m.fun <= 1e-12: return dict(cls="UNBOUNDED", lo=None, hi=None, note="denominator may reach 0")
    if any(v is None for v in list(S.hi.values()) + [None] * 0) and any(S.hi.get(k) is None for k in S.names):
        pass  # unbounded boxes are fine; LP below reports status
    n = len(S.names); Aeq, beq, Aub, bub, b = _mats(S)
    # variables [y (n), t]; constraints transformed to homogeneous form
    rows_eq = [np.r_[Aeq[i], -beq[i]] for i in range(len(beq))] if Aeq is not None else []
    rows_eq.append(np.r_[dn, 0.0]); rhs_eq = [0.0] * len(rows_eq); rhs_eq[-1] = 1.0
    rows_ub, rhs_ub = [], []
    if Aub is not None:
        for i in range(len(bub)): rows_ub.append(np.r_[Aub[i], -bub[i]]); rhs_ub.append(0.0)
    for j, (l, h) in enumerate(b):
        if l is not None: e = np.zeros(n + 1); e[j] = -1; e[n] = l; rows_ub.append(e); rhs_ub.append(0.0)
        if h is not None: e = np.zeros(n + 1); e[j] = 1; e[n] = -h; rows_ub.append(e); rhs_ub.append(0.0)
    cn = np.r_[[float(num.get(k, 0)) for k in S.names], 0.0]
    bnds = [(None, None)] * n + [(0, None)]
    kw = dict(A_ub=np.array(rows_ub) if rows_ub else None, b_ub=rhs_ub or None, A_eq=np.array(rows_eq), b_eq=rhs_eq, bounds=bnds, method="highs")
    lo, hi = linprog(cn, **kw), linprog(-cn, **kw)
    if lo.status != 0 or hi.status != 0: return dict(cls="UNBOUNDED", lo=None, hi=None)
    l, h = lo.fun, -hi.fun
    return dict(cls="POINT" if h - l <= tol else "BOUNDED", lo=l, hi=h)

def interval_outer(expr, boxes):
    """Naive interval arithmetic (OUTER bound, ignores dependency). expr: ('var',n)|('const',c)|(op,a,b), op in + - * /."""
    t = expr[0]
    if t == "var": return boxes[expr[1]]
    if t == "const": return (expr[1], expr[1])
    a, b = interval_outer(expr[1], boxes), interval_outer(expr[2], boxes)
    if t == "+": return (a[0] + b[0], a[1] + b[1])
    if t == "-": return (a[0] - b[1], a[1] - b[0])
    if t == "*": v = [x * y for x in a for y in b]; return (min(v), max(v))
    if t == "/":
        if b[0] <= 0 <= b[1]: return (-np.inf, np.inf)
        v = [x / y for x in a for y in b]; return (min(v), max(v))
