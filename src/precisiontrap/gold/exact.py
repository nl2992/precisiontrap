"""Exact, certificate-producing gold engine for LINEAR evidence systems (release 1 scope).

Scope: real variables, rational coefficients, linear equalities, non-strict inequalities, linear targets.
Ratios, integer variables, strict inequalities and non-convex evidence are UNSUPPORTED_DOMAIN (raise).

All arithmetic is `fractions.Fraction`. Floats are rejected at the boundary (parse decimal strings instead).
Solving uses a two-phase Bland simplex in exact arithmetic. The solver is NOT trusted: every answer carries a
certificate that `verify_*` re-checks by independent exact arithmetic over the ORIGINAL system:
  OPTIMAL     primal feasible point + dual multipliers with equal objective (weak duality)
  INFEASIBLE  Farkas multipliers
  UNBOUNDED   feasible point + improving recession ray
`GoldResult.certified` is True only when every certificate verifies. Solver status is separate from gold class.
Identified set of a linear target over a convex polytope is a closed-where-finite interval [lo, hi]."""
from __future__ import annotations
from dataclasses import dataclass, field
from fractions import Fraction as F
import re

class UnsupportedDomain(Exception): pass

_NUM = re.compile(r"[+-]?\d{1,30}(\.\d{1,30})?|[+-]?\d{1,30}/\d{1,30}")
def parse_rational(v) -> F:
    """Exact parse of ints, Fractions and plain decimal / a/b strings (<=30 digits). Floats are refused (binary rounding);
    exponent notation is refused (a model answer like '1e400000000' must be a parse failure, not a hang)."""
    if isinstance(v, bool) or isinstance(v, float): raise TypeError(f"refusing float/bool {v!r}; pass a decimal string")
    if isinstance(v, (int, F)): return F(v)
    if isinstance(v, str):
        s = v.strip().replace(",", "")
        if not _NUM.fullmatch(s): raise ValueError(f"not a plain decimal or fraction: {v[:40]!r}")
        return F(s)
    raise TypeError(f"cannot parse {v!r}")

@dataclass
class System:
    names: list
    lo: dict = field(default_factory=dict)      # name -> rational or None
    hi: dict = field(default_factory=dict)
    eq: list = field(default_factory=list)      # (coef dict, rhs): coef.x == rhs
    le: list = field(default_factory=list)      # (coef dict, rhs): coef.x <= rhs
    def normalized(self):
        """(A_eq, b_eq, A_ub, b_ub) over free variables; bounds become <= rows. All Fractions."""
        n = len(self.names); ix = {k: i for i, k in enumerate(self.names)}
        def row(c):
            r = [F(0)] * n
            for k, a in c.items():
                if k not in ix: raise UnsupportedDomain(f"unknown variable {k}")
                r[ix[k]] += parse_rational(a)
            return r
        Ae = [row(c) for c, _ in self.eq]; be = [parse_rational(r) for _, r in self.eq]
        Au = [row(c) for c, _ in self.le]; bu = [parse_rational(r) for _, r in self.le]
        for k in self.names:
            if self.lo.get(k) is not None:
                r = [F(0)] * n; r[ix[k]] = F(-1); Au.append(r); bu.append(-parse_rational(self.lo[k]))
            if self.hi.get(k) is not None:
                r = [F(0)] * n; r[ix[k]] = F(1); Au.append(r); bu.append(parse_rational(self.hi[k]))
        return Ae, be, Au, bu

# ---------- exact linear algebra ----------
def _solve(M, b):
    """Solve square M z = b exactly (Gauss-Jordan). M nonsingular by construction (a basis)."""
    m = len(M); A = [list(M[i]) + [b[i]] for i in range(m)]
    for c in range(m):
        p = next(i for i in range(c, m) if A[i][c] != 0)
        A[c], A[p] = A[p], A[c]
        inv = 1 / A[c][c]; A[c] = [v * inv for v in A[c]]
        for i in range(m):
            if i != c and A[i][c] != 0:
                f = A[i][c]; A[i] = [x - f * y for x, y in zip(A[i], A[c])]
    return [A[i][m] for i in range(m)]

def _T(M): return [list(r) for r in zip(*M)] if M else []
def _dot(a, b): return sum((x * y for x, y in zip(a, b)), F(0))

# ---------- simplex on  min cost.z, M z = b, z>=0 (artificial columns appended, signed so basis starts feasible) ----------
def _simplex(cols, b, cost, basis, forbidden, max_iter):
    """cols: list of column vectors; basis: list of column indices. Returns (status, z_by_col, y, basis)."""
    m = len(b)
    for _ in range(max_iter):
        B = _T([cols[j] for j in basis])                    # m x m
        xb = _solve(B, b)
        y = _solve(_T(B), [cost[j] for j in basis])
        enter = None
        for j in range(len(cols)):
            if j in basis or j in forbidden: continue
            if cost[j] - _dot(y, cols[j]) < 0: enter = j; break   # Bland: smallest index
        if enter is None: return "OPTIMAL", xb, y, basis
        u = _solve(B, cols[enter])
        best = None
        for i in range(m):
            if u[i] > 0:
                r = xb[i] / u[i]
                if best is None or r < best[0] or (r == best[0] and basis[i] < basis[best[1]]): best = (r, i)
        if best is None: return "UNBOUNDED", xb, y, (basis, enter, u)
        basis = list(basis); basis[best[1]] = enter
    return "TIMEOUT", None, None, basis

def _lp(Ae, be, Au, bu, c, max_iter=20000):
    """min c.x over {Ae x = be, Au x <= bu}, x free. Returns dict(status, ...) with certificates in ORIGINAL space."""
    n = len(c); me, mu = len(Ae), len(Au); m = me + mu
    if m == 0:
        if all(v == 0 for v in c): return dict(status="OPTIMAL", x=[F(0)] * n, value=F(0), lam=[], mu=[])
        return dict(status="UNBOUNDED", x0=[F(0)] * n, ray=[-v for v in c])
    # std columns: x+ (n), x- (n), slack (mu), artificial (m)
    A = [list(r) for r in Ae] + [list(r) for r in Au]; b = list(be) + list(bu)
    cols = [[A[i][k] for i in range(m)] for k in range(n)] + [[-A[i][k] for i in range(m)] for k in range(n)]
    for j in range(mu): cols.append([F(1) if i == me + j else F(0) for i in range(m)])
    nstruct = len(cols); sgn = [F(1) if b[i] >= 0 else F(-1) for i in range(m)]
    for i in range(m): cols.append([sgn[i] if r == i else F(0) for r in range(m)])
    art = set(range(nstruct, nstruct + m)); basis = [nstruct + i for i in range(m)]
    c1 = [F(0)] * nstruct + [F(1)] * m
    st, xb, y, basis = _simplex(cols, b, c1, basis, set(), max_iter)
    if st == "TIMEOUT": return dict(status="TIMEOUT")
    w = sum((xb[i] for i in range(m) if basis[i] in art), F(0))
    if w > 0:   # Farkas: y A_std <= 0 on structural cols, y.b > 0  ->  multipliers (-y_eq, -y_ub)
        return dict(status="INFEASIBLE", lam=[-v for v in y[:me]], mu=[-v for v in y[me:]])
    # drive artificials out of the basis where possible
    for i in range(m):
        if basis[i] in art:
            B = _T([cols[j] for j in basis])
            for j in range(nstruct):
                if j in basis: continue
                if _solve(B, cols[j])[i] != 0: basis[i] = j; break
    cstd = [c[k] for k in range(n)] + [-c[k] for k in range(n)] + [F(0)] * (mu + m)
    st, xb, y, extra = _simplex(cols, b, cstd, basis, art, max_iter)
    if st == "TIMEOUT": return dict(status="TIMEOUT")
    zfull = [F(0)] * len(cols)
    if st == "UNBOUNDED":
        bas, enter, u = extra
        B = _T([cols[j] for j in bas]); xb0 = _solve(B, b)
        for i, j in enumerate(bas): zfull[j] = xb0[i]
        x0 = [zfull[k] - zfull[n + k] for k in range(n)]
        d = [F(0)] * len(cols); d[enter] = F(1)
        for i, j in enumerate(bas): d[j] = -u[i]
        return dict(status="UNBOUNDED", x0=x0, ray=[d[k] - d[n + k] for k in range(n)])
    bas = extra
    for i, j in enumerate(bas): zfull[j] = xb[i]
    x = [zfull[k] - zfull[n + k] for k in range(n)]
    # y solves B^T y = c_B in std rows (eq rows then ub rows): c = Ae^T y_eq + Au^T y_ub, y_ub <= 0
    return dict(status="OPTIMAL", x=x, value=_dot(c, x), lam=list(y[:me]), mu=[-v for v in y[me:]])

# ---------- independent certificate verifiers (original system, exact) ----------
def _feasible(Ae, be, Au, bu, x):
    return (all(_dot(r, x) == b for r, b in zip(Ae, be)) and all(_dot(r, x) <= b for r, b in zip(Au, bu)))

def verify_optimal(Ae, be, Au, bu, c, x, lam, mu):
    """min c.x: x feasible; mu>=0; c = Ae^T lam - Au^T mu; c.x == lam.be - mu.bu  (weak duality => optimal)."""
    if not _feasible(Ae, be, Au, bu, x) or any(v < 0 for v in mu): return False
    n = len(c)
    for k in range(n):
        if sum((lam[i] * Ae[i][k] for i in range(len(Ae))), F(0)) - sum((mu[j] * Au[j][k] for j in range(len(Au))), F(0)) != c[k]: return False
    return _dot(c, x) == _dot(lam, be) - _dot(mu, bu)

def verify_infeasible(Ae, be, Au, bu, lam, mu):
    """Farkas: mu>=0, lam.Ae + mu.Au == 0, lam.be + mu.bu < 0."""
    if any(v < 0 for v in mu): return False
    n = len(Ae[0]) if Ae else (len(Au[0]) if Au else 0)
    for k in range(n):
        if sum((lam[i] * Ae[i][k] for i in range(len(Ae))), F(0)) + sum((mu[j] * Au[j][k] for j in range(len(Au))), F(0)) != 0: return False
    return _dot(lam, be) + _dot(mu, bu) < 0

def verify_unbounded(Ae, be, Au, bu, c, x0, ray):
    """x0 feasible; Ae ray == 0; Au ray <= 0; c.ray < 0  (objective -> -inf)."""
    return (_feasible(Ae, be, Au, bu, x0) and all(_dot(r, ray) == 0 for r in Ae)
            and all(_dot(r, ray) <= 0 for r in Au) and _dot(c, ray) < 0)

@dataclass
class GoldResult:
    solver_status: str            # OPTIMAL | INFEASIBLE | TIMEOUT | UNSUPPORTED_DOMAIN | NUMERICAL_ERROR
    cls: str | None               # POINT | BOUNDED | UNBOUNDED | INFEASIBLE | None (when no class could be certified)
    lo: F | None = None           # None = -inf when cls in UNBOUNDED, else absent
    hi: F | None = None           # None = +inf when cls in UNBOUNDED
    lo_inf: bool = False
    hi_inf: bool = False
    certified: bool = False
    note: str = ""
    def as_dict(self): return {k: (str(v) if isinstance(v, F) else v) for k, v in self.__dict__.items()}

def identify(S: System, target: dict, max_iter=20000) -> GoldResult:
    """Identified set of the linear target over S: certified exactly or reported as uncertified with a reason."""
    try:
        Ae, be, Au, bu = S.normalized()
        n = len(S.names); ix = {k: i for i, k in enumerate(S.names)}
        t = [F(0)] * n
        for k, a in target.items():
            if k not in ix: raise UnsupportedDomain(f"unknown target variable {k}")
            t[ix[k]] = parse_rational(a)
    except UnsupportedDomain as e:
        return GoldResult("UNSUPPORTED_DOMAIN", None, note=str(e))
    ends = {}
    for side, c in (("lo", t), ("hi", [-v for v in t])):
        r = _lp(Ae, be, Au, bu, c, max_iter)
        if r["status"] == "TIMEOUT": return GoldResult("TIMEOUT", None, note=f"{side} solve hit iteration cap")
        if r["status"] == "INFEASIBLE":
            ok = verify_infeasible(Ae, be, Au, bu, r["lam"], r["mu"])
            return GoldResult("INFEASIBLE", "INFEASIBLE", certified=ok, note="" if ok else "Farkas certificate failed")
        if r["status"] == "UNBOUNDED":
            ok = verify_unbounded(Ae, be, Au, bu, c, r["x0"], r["ray"])
            ends[side] = ("inf", ok)
        else:
            ok = verify_optimal(Ae, be, Au, bu, c, r["x"], r["lam"], r["mu"])
            v = r["value"]; ends[side] = ("fin", ok, v if side == "lo" else -v)
    certified = all(e[1] for e in ends.values())
    lo_inf, hi_inf = ends["lo"][0] == "inf", ends["hi"][0] == "inf"
    lo = None if lo_inf else ends["lo"][2]; hi = None if hi_inf else ends["hi"][2]
    cls = "UNBOUNDED" if (lo_inf or hi_inf) else ("POINT" if lo == hi else "BOUNDED")
    return GoldResult("OPTIMAL", cls, lo, hi, lo_inf, hi_inf, certified, "" if certified else "certificate verification failed")
