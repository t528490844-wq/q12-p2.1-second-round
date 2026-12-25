# -*- coding: utf-8 -*-
"""
Research-only exact SDF near predicate prototypes for 7 ellipsoids + 5 Bezier frusta.
All decisions use exact rational arithmetic + Sturm sequences (no epsilon, no tolerance).
Not production code. Research verification only.
"""
from fractions import Fraction
from math import isqrt
import exact_math as em


class QIv:
    """Exact rational interval (Fraction endpoints, exact arithmetic without rounding error)."""
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = Fraction(lo)
        self.hi = Fraction(lo if hi is None else hi)
        assert self.lo <= self.hi

    def __add__(self, o):
        o = o if isinstance(o, QIv) else QIv(o)
        return QIv(self.lo + o.lo, self.hi + o.hi)

    def __neg__(self):
        return QIv(-self.hi, -self.lo)

    def __sub__(self, o):
        return self + (-o if isinstance(o, QIv) else QIv(-o))

    def __mul__(self, o):
        o = o if isinstance(o, QIv) else QIv(o)
        vals = [self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi]
        return QIv(min(vals), max(vals))

    def __truediv__(self, o):
        o = o if isinstance(o, QIv) else QIv(o)
        assert o.lo > 0 or o.hi < 0, f"QIv division by interval containing zero: {o.lo},{o.hi}"
        vals = [Fraction(1) / o.lo, Fraction(1) / o.hi]
        return self * QIv(min(vals), max(vals))

    def width(self):
        return self.hi - self.lo

    def __pow__(self, n):
        if n == 0:
            return QIv(1)
        if n % 2 == 1:
            return QIv(self.lo ** n, self.hi ** n)
        vals = [self.lo ** n, self.hi ** n]
        if self.lo <= 0 <= self.hi:
            vals.append(Fraction(0))
        return QIv(min(vals), max(vals))

    def __repr__(self):
        return f"QIv({self.lo},{self.hi})"


def qiv_poly_eval(p, x_iv):
    acc = QIv(0)
    for c in reversed(p):
        acc = acc * x_iv + QIv(c)
    return acc


def sqrt_fraction_interval(q, n_iter=40):
    """Certified rational interval for sqrt(q), q>=0, via fixed n_iter bisections (exact Fraction)."""
    q = Fraction(q)
    if q < 0:
        raise ValueError("sqrt of negative")
    if q == 0:
        return QIv(0, 0)
    # integer sqrt of scaled integers for sharp rational bounds with denominator 10^k? Use bisection on [0, upper]
    up = q if q < 1 else q
    lo = Fraction(0)
    for _ in range(n_iter):
        m = (lo + up) / 2
        if m * m <= q:
            lo = m
        else:
            up = m
    return QIv(lo, up)


def sqrt_fraction_exact_if_square(q):
    q = Fraction(q)
    assert q >= 0
    n, d = isqrt(q.numerator), isqrt(q.denominator)
    if n * n == q.numerator and d * d == q.denominator:
        return Fraction(n, d)
    return None


def refine_isolated_root_interval(P, l, u, steps):
    """Fixed `steps` bisection refinements preserving single-root isolation (bounded loop)."""
    P = em.trim(P)
    l, u = Fraction(l), Fraction(u)
    for _ in range(steps):
        m = (l + u) / 2
        if em.poly_eval(P, m) == 0:
            # exact rational root found: return singleton interval
            return QIv(m, m), True
        # count roots in (l,m) and (m,u) on squarefree P (m not root, l,u not roots)
        n_left = em.sturm_roots_in_open_interval_helper(P, l, m)
        if n_left == 1:
            u = m
        else:
            l = m
    return QIv(l, u), False


def ellipsoid_regular_poly(center, radii, d2_offsets):
    """Construct P(lam) and metadata from exact squared half-axes and squared offsets."""
    groups = {}
    for i in range(3):
        s = radii[i] * radii[i]
        groups.setdefault(s, []).append(i)
    s_list = sorted(groups.keys())  # distinct s_1 < ... < s_k
    # c_j = s_j * sum_{i in G_j} d_i^2
    c_list = [s * sum(d2_offsets[i] for i in groups[s]) for s in s_list]
    poles = [-s for s in s_list]  # -s_1 > -s_2 ... (descending numeric: -s_1 largest)
    # P(lam) = sum_j c_j prod_{l!=j}(s_l+lam)^2 - prod_l(s_l+lam)^2
    P = [Fraction(0)]
    full_prod = [Fraction(1)]
    for s in s_list:
        full_prod = em.poly_mul(full_prod, [s, Fraction(1)])
    full_prod = em.poly_pow(full_prod, 2)
    P = em.poly_sub(P, full_prod)
    for j, s in enumerate(s_list):
        pr = [Fraction(1)]
        for l, sl in enumerate(s_list):
            if l != j:
                pr = em.poly_mul(pr, em.poly_pow([sl, Fraction(1)], 2))
        P = em.poly_add(P, em.poly_scale(pr, c_list[j]))
    P = em.trim(P)
    # exact deflation of rational pole roots
    pole_deflated = []
    P_clean = P
    for s in s_list:
        pole = -s
        while em.poly_eval(P_clean, pole) == 0 and em.deg(P_clean) >= 1:
            P_clean = em.poly_div_exact(P_clean, [-pole, Fraction(1)])
            pole_deflated.append(pole)
    return trim_monic_or_raw(P_clean), s_list, groups, poles, pole_deflated


def trim_monic_or_raw(p):
    return em.trim(p)


def ellipsoid_exact_near(p, center, radii, delta, n_refine=36):
    p = [Fraction(x) for x in p]
    center = [Fraction(x) for x in center]
    radii = [Fraction(r) for r in radii]
    delta = Fraction(delta)
    d2_off = [(p[i] - center[i]) ** 2 for i in range(3)]
    r2 = [r * r for r in radii]
    return ellipsoid_exact_near_from_d2(d2_off, r2, delta, n_refine=n_refine)


def ellipsoid_exact_near_from_d2(d2_off, r2_list, delta=None, delta_sq=None, n_refine=36):
    """
    Exact near predicate: d_boundary(p) <= delta  (equivalently d^2 <= delta^2) for ellipsoid.
    Pass either exact rational `delta` (>0) or exact rational squared threshold `delta_sq` (>=0).
    Accepts exact squared coordinate offsets d2_off[i] = (p_i-c_i)^2 and squared semi-axes s_i = r_i^2.
    """
    d2_off = [Fraction(x) for x in d2_off]
    s_axis_sq = [Fraction(s) for s in r2_list]  # s_i = r_i^2 (squared semi-axes)
    if (delta is None) == (delta_sq is None):
        raise ValueError("pass exactly one of delta or delta_sq")
    delta2 = Fraction(delta_sq) if delta_sq is not None else Fraction(delta) ** 2
    if delta2 < 0:
        raise ValueError("negative squared threshold")
    q_in = sum(d2_off[i] / s_axis_sq[i] for i in range(3))
    in_sign = -1 if q_in < 1 else (0 if q_in == 1 else 1)

    groups = {}
    for i in range(3):
        groups.setdefault(s_axis_sq[i], []).append(i)
    s_list = sorted(groups.keys())
    c_list = [s * sum(d2_off[i] for i in groups[s]) for s in s_list]
    poles = [-s for s in s_list]
    full_prod = [Fraction(1)]
    for s in s_list:
        full_prod = em.poly_mul(full_prod, [s, Fraction(1)])
    P = em.poly_scale(em.poly_pow(full_prod, 2), -1)
    for j, s in enumerate(s_list):
        pr = [Fraction(1)]
        for l, sl in enumerate(s_list):
            if l != j:
                pr = em.poly_mul(pr, em.poly_pow([sl, Fraction(1)], 2))
        P = em.poly_add(P, em.poly_scale(pr, c_list[j]))
    P = em.trim(P)
    P_clean = P
    pole_deflated = []
    for s in s_list:
        pole = -s
        while em.poly_eval(P_clean, pole) == 0 and em.deg(P_clean) >= 1:
            P_clean = em.poly_div_exact(P_clean, [-pole, Fraction(1)])
            pole_deflated.append(pole)
    P_clean = em.trim(P_clean)
    P_sf = em.squarefree_part(P_clean) if em.deg(P_clean) >= 1 else P_clean

    # Isolate distinct real regular roots of P_clean (poles already removed)
    raw_roots, iso_stats = em.isolate_real_roots(P_clean) if em.deg(P_clean) >= 1 else ([], {"bisections": 0})
    # Verify pole partition: sum of root counts in open pole intervals equals number of distinct real roots
    sorted_poles_asc = sorted(poles)  # ascending numeric: -s_k < ... < -s_1
    bounds = [-em.cauchy_root_bound(P_clean) - 1] + sorted_poles_asc + [em.cauchy_root_bound(P_clean) + 1] if em.deg(P_clean) >= 1 else []
    ch_sf = em.sturm_chain(P_sf) if em.deg(P_sf) >= 1 else None
    counts_sum = 0
    if ch_sf:
        for a, b in zip(bounds[:-1], bounds[1:]):
            # endpoints at poles not roots of P_clean; verify
            assert em.poly_eval(P_sf, a) != 0 and em.poly_eval(P_sf, b) != 0
            counts_sum += em.sturm_roots_in_open(ch_sf, a, b)
    assert counts_sum == len(raw_roots), f"pole interval partition sum {counts_sum} != isolated root count {len(raw_roots)}"

    # Build A(lam), B(lam) for squared distance at regular roots:
    # d^2(lam) = lam^2 * sum_i d_i^2/(s_i+lam)^2 = A(lam)/B(lam)
    # A(lam) = lam^2 * sum_i d_i^2 prod_{j!=i}(s_j+lam)^2 ; B(lam) = prod_j(s_j+lam)^2
    sum_A = [Fraction(0)]
    for i in range(3):
        pr = [Fraction(1)]  # prod_{j != i} (s_j + lam)^2
        for j in range(3):
            if j != i:
                pr = em.poly_mul(pr, em.poly_pow([s_axis_sq[j], Fraction(1)], 2))
        sum_A = em.poly_add(sum_A, em.poly_scale(pr, d2_off[i]))
    lam_sq = [Fraction(0), Fraction(0), Fraction(1)]  # lambda^2 common factor outside the sum
    A_poly = em.poly_mul(lam_sq, sum_A)
    B_poly = [Fraction(1)]
    for i in range(3):
        B_poly = em.poly_mul(B_poly, em.poly_pow([s_axis_sq[i], Fraction(1)], 2))
    # H_delta(lam) = A(lam) - delta^2 B(lam): exact sign at isolated root decides d_reg^2 vs delta^2 (no division rounding!)
    H_delta = em.poly_sub(A_poly, em.poly_scale(B_poly, delta2))

    candidates_info = []
    # Track exact squared distance intervals and exact <,=,> classification per regular root
    any_leq = False
    all_gt = True
    matched_kinds = []
    for idx, rt in enumerate(raw_roots):
        if rt["type"] == "point":
            lam_q = rt["value"]
            assert em.poly_eval(P_clean, lam_q) == 0
            assert em.poly_eval(P_sf, lam_q) == 0
            lam_iv = QIv(lam_q, lam_q)
            # exact sign of H_delta(lam_q)
            hv = em.poly_eval(H_delta, lam_q)
            cmp_sign = 0 if hv == 0 else (1 if hv > 0 else -1)
            exact_point = True
        else:
            l, u = rt["lo"], rt["hi"]
            # fixed refinement for interval reporting (bounded loop)
            assert em.poly_eval(P_sf, l) != 0 and em.poly_eval(P_sf, u) != 0
            lam_iv, is_pt = refine_isolated_root_interval(P_sf, l, u, n_refine) if em.deg(P_sf) >= 1 else (QIv((l + u) / 2), False)
            if is_pt:
                hv = em.poly_eval(H_delta, lam_iv.lo)
                cmp_sign = 0 if hv == 0 else (1 if hv > 0 else -1)
                exact_point = True
            else:
                # exact sign at unique isolated root of square-free P_sf via Sturm-Tarski
                cmp_sign = em.sign_at_isolated_root(P_sf, H_delta, l, u)
                exact_point = False
        # compute d^2 interval via lam_iv on A/B (avoid poles inside interval since lam_iv narrowed away from poles)
        # verify no pole lies inside lam_iv
        lam_den_ok = all((lam_iv.lo - s) * (lam_iv.hi - s) > 0 for s in s_list)
        d2_iv = None
        if lam_den_ok:
            # exact QIv polynomial evaluation of A(lam), B(lam) on refined isolating interval
            d2_iv = qiv_poly_eval(A_poly, lam_iv) / qiv_poly_eval(B_poly, lam_iv)
        candidates_info.append({"kind": "regular", "index": idx, "lam_iv": (str(lam_iv.lo), str(lam_iv.hi)), "cmp_d2_vs_delta2": cmp_sign, "d2_iv": str(d2_iv) if d2_iv else None})
        if cmp_sign <= 0:
            any_leq = True
            matched_kinds.append("regular_tie" if cmp_sign == 0 else "regular_lt")
        if cmp_sign != 1:
            all_gt = False

    # Singular branches: exact rational values d_j^2 (use d_i^2 == 0 for group feasibility)
    singular = []
    for j, s in enumerate(s_list):
        G = groups[s]
        feasible_cond = all(d2_off[i] == 0 for i in G)
        Qj = Fraction(0)
        for l_idx, sl in enumerate(s_list):
            if sl != s:
                # Q_j = sum_{l != j} c_l / (s_l - s_j)^2
                Qj += (sl * sum(d2_off[i] for i in groups[sl])) / ((sl - s) ** 2)
        Sj = s * (1 - Qj)
        # d_j^2 = s_j * (1 - sum_{l != j} c_l / (s_j*(s_l - s_j)^2)? use verified P2 formula 3.4:
        # d_j^2 = S_j + sum_{i not in G_j} (d_i s_j/(r_i^2 - s_j))^2 = s_j*(1 - sum_{l != j} d_l^2/(r_l^2 - s_j))
        other_d2_term = sum(sum(d2_off[i] for i in groups[sl]) / (sl - s) for sl in s_list if sl != s)
        dj2 = s * (1 - other_d2_term)
        if feasible_cond and Sj >= 0:
            assert Sj >= 0
            cmp_s = -1 if dj2 < delta2 else (0 if dj2 == delta2 else 1)
            singular.append({"s": str(s), "S_j": str(Sj), "d2_j": str(dj2), "cmp": cmp_s})
            if cmp_s <= 0:
                any_leq = True
                matched_kinds.append("singular_tie" if cmp_s == 0 else "singular_lt")
            if cmp_s != 1:
                all_gt = False

    assert any_leq == (not all_gt), "candidate partition logic inconsistency"
    decision = bool(any_leq)
    proof_kind = None
    if decision:
        for k in ("regular_tie", "singular_tie", "regular_lt", "singular_lt"):
            if k in matched_kinds:
                proof_kind = k
                break
    return {
        "near": decision,
        "in_sign": in_sign,
        "q_in_minus_1": str(q_in - 1),
        "proof_kind": proof_kind if decision else "all_candidates_strictly_gt",
        "matched_kinds": matched_kinds,
        "regular_root_count": len(raw_roots),
        "singular_feasible_count": len(singular),
        "pole_roots_deflated": len(pole_deflated),
        "P_clean_deg": em.deg(P_clean),
        "bisections": iso_stats.get("bisections", 0),
        "candidates": candidates_info,
        "singular": singular,
    }
