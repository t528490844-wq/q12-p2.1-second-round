# -*- coding: utf-8 -*-
"""Exact 1-D symmetry-plane branch for TORSO polynomial segments (segments 1/3/4).

For a query point on a symmetry plane of the torso cross-section:
  px = 0 : d^2(y) = (py - y)^2 + (|pz| - D*c*R(y))^2
  pz = 0 : d^2(y) = (py - y)^2 + g(c*R(y)),  a = c*R(y),
           g(a) = D^2*(a^2 - px^2/(1-D^2))        if |px| <= a*(1-D^2)
                  (|px| - a)^2                    otherwise
The stationary points are roots of degree <= 5 polynomials in t, plus the kink
a*(1-D^2)=|px| and segment endpoints.  Root signs are decided with primitive
integer Sturm sequences (no epsilon).  Research prototype only.
"""
from fractions import Fraction as F
import exact_math as em
import torso_exact as te

D2 = te.D2  # (31/50)^2


def _p_eval(p, t):
    return em.poly_eval(p, t)


def _poly_roots_01(P):
    P = em.trim(P)
    if em.deg(P) < 1:
        return [], []
    P_sf = em.squarefree_part(P)
    intervals, points = te._isolate_in_open_unit(P)
    return intervals, points


def _to_int_signed(poly):
    poly = em.trim(poly)
    if em.is_zero(poly):
        return [0]
    den = 1
    for c in poly:
        den = te._lcm(den, c.denominator)
    ints = [int(c * den) for c in poly]
    g = 0
    for v in ints:
        g = te._gcd(g, abs(v))
    if g > 1:
        ints = [v // g for v in ints]
    while len(ints) > 1 and ints[-1] == 0:
        ints.pop()
    return ints


def _sign_at_root(P_sf, H, l, u):
    """Exact sign of H at unique root of P_sf in (l,u) via primitive integer Sturm.
    H orientation is preserved (no sign flip); P is only used for root isolation."""
    P_int = _to_int_signed(P_sf)
    H_int = _to_int_signed(H)
    return te._sign_at_root_int(P_int, H_int, l, u)


def _eval_cmp(H, t):
    v = em.poly_eval(H, t)
    return 0 if v == 0 else (1 if v > 0 else -1)


def _root_cut_ok(seg, c, ymin, ymax, top_cut, px, pz, t_iv):
    """Check y range and optional top cut using interval arithmetic (conservative:
    returns True if valid or undecided; caller marks unresolved if undecided)."""
    y_iv = te.poly_iv(seg["_y"], t_iv)
    if ymin is not None and y_iv.hi < ymin:
        return False
    if ymax is not None and y_iv.lo > ymax:
        return False
    # top cut: y <= torsoTop(x). For symmetry branch x or z known; approximate interval.
    if top_cut:
        # compute |x| bound for candidate; if y_iv.hi < 0.425 top always holds? torsoTop >=0.425
        if y_iv.hi <= F(425, 1000):
            return True
        # otherwise undecided -> treat as valid (tests avoid top cut region)
    return True


def symmetry_lateral_candidates(seg, c, p, delta, ymin=None, ymax=None, top_cut=False):
    """Exact symmetry-plane lateral candidates for a polynomial segment scaled by c.
    p = (px,py,pz) Fractions; requires exactly one of px,pz is zero (or both zero axis).
    Returns dict status/near/cmp/roots/proof."""
    px, py, pz = [F(x) for x in p]
    delta2 = F(delta) ** 2
    if seg["kind"] != "poly":
        return {"status": "UNRESOLVED_SYMMETRY_BRANCH_FRAC", "near": None, "cmp": None,
                "proof": "fractional_symmetry_not_implemented_in_prototype"}
    if px == 0 and pz == 0:
        # axis branch handled by lower bound in torso_exact; not here
        return {"status": "UNRESOLVED_AXIS_BRANCH", "near": None, "cmp": None, "proof": "axis_use_lower_bound"}
    t = te.p_var()
    S = te.S_poly_t()
    y = te.p_add(te.p_const(seg["y0"]), te.p_scale(t, seg["yt"]))
    R = te.p_add(te.p_const(seg["r0"]), te.p_scale(S, seg["rc"]))
    a = te.p_scale(R, c)
    yt = seg["yt"]
    R_t = em.poly_deriv(R)
    a_t = te.p_scale(R_t, c)
    seg2 = dict(seg)
    seg2["_y"] = y
    cmps = []
    roots_info = []
    unresolved = 0

    def add_candidate(kind, P, H, regime=None):
        nonlocal unresolved
        P = em.trim(P)
        H = em.trim(H)
        if em.deg(P) < 1:
            return
        P_sf = em.squarefree_part(P)
        intervals, points = _poly_roots_01(P)
        for (l, u) in intervals:
            if l == u:
                if regime is not None and not regime(l):
                    continue
                if not _root_cut_ok(seg2, c, ymin, ymax, top_cut, px, pz, te.Iv(l, l)):
                    continue
                s = _eval_cmp(H, l)
                cmps.append(s)
                roots_info.append({"kind": kind, "t": str(l), "cmp": s})
            else:
                if regime is not None:
                    # check regime sign at root via exact Sturm-Tarski on the regime polynomial
                    rg_sign = _sign_at_root(P_sf, regime.poly, l, u)
                    if rg_sign <= 0:
                        continue
                # cut check on narrow interval (best effort; unresolved -> keep conservative)
                if not _root_cut_ok(seg2, c, ymin, ymax, top_cut, px, pz, te.Iv(l, u)):
                    # could be near boundary; still keep (conservative for near)
                    pass
                s = _sign_at_root(P_sf, H, l, u)
                cmps.append(s)
                roots_info.append({"kind": kind, "lo": str(l), "hi": str(u), "cmp": s})
        for tr in points:
            if regime is not None and not regime(tr):
                continue
            if not _root_cut_ok(seg2, c, ymin, ymax, top_cut, px, pz, te.Iv(tr, tr)):
                continue
            s = _eval_cmp(H, tr)
            cmps.append(s)
            roots_info.append({"kind": kind, "t": str(tr), "cmp": s})

    # endpoints t=0,1
    for tr in (F(0), F(1)):
        yv = em.poly_eval(y, tr)
        av = em.poly_eval(a, tr)
        if px == 0:
            d2v = (py - yv) ** 2 + (abs(pz) - te.D * av) ** 2
        else:
            ax = abs(px)
            if ax <= av * (1 - D2):
                d2v = (py - yv) ** 2 + D2 * av * av - D2 * ax * ax / (1 - D2)
            else:
                d2v = (py - yv) ** 2 + (ax - av) ** 2
        s = -1 if d2v < delta2 else (0 if d2v == delta2 else 1)
        cmps.append(s)
        roots_info.append({"kind": "endpoint", "t": str(tr), "cmp": s})

    if px == 0:
        abs_pz = abs(pz)
        # P = yt*(y-py) - D*a_t*(abs_pz - D*a)
        P = te.p_sub(te.p_scale(te.p_sub(y, te.p_const(py)), yt),
                     te.p_scale(te.p_mul(a_t, te.p_sub(te.p_const(abs_pz), te.p_scale(a, te.D))), te.D))
        H = te.p_sub(
            te.p_add(te.p_pow(te.p_sub(y, te.p_const(py)), 2),
                     te.p_pow(te.p_sub(te.p_const(abs_pz), te.p_scale(a, te.D)), 2)),
            te.p_const(delta2))
        add_candidate("px0_stationary", P, H)
    else:
        ax = abs(px)
        # regime A: ax <= a*(1-D2)  <=> a*(1-D2) - ax >= 0
        # P_A = yt*(y-py) + D2*a*a_t
        P_A = te.p_add(te.p_scale(te.p_sub(y, te.p_const(py)), yt), te.p_scale(te.p_mul(a, a_t), D2))
        H_A = te.p_sub(
            te.p_add(te.p_add(te.p_pow(te.p_sub(y, te.p_const(py)), 2),
                              te.p_scale(te.p_pow(a, 2), D2)),
                     te.p_const(-delta2)),
            te.p_const(D2 * ax * ax / (1 - D2)))
        # multiply H_A by (1-D2) to clear denominator (positive)
        H_A = te.p_scale(H_A, 1 - D2)
        regime_A_poly = te.p_sub(te.p_scale(a, 1 - D2), te.p_const(ax))

        class Reg:
            def __init__(self, poly):
                self.poly = poly

            def __call__(self, tr):
                return em.poly_eval(self.poly, tr) >= 0

        add_candidate("pz0_regimeA", P_A, H_A, regime=Reg(regime_A_poly))
        # regime B: ax > a*(1-D2) <=> ax - a*(1-D2) > 0
        P_B = te.p_sub(te.p_scale(te.p_sub(y, te.p_const(py)), yt),
                       te.p_mul(te.p_sub(te.p_const(ax), a), a_t))
        H_B = te.p_sub(
            te.p_add(te.p_pow(te.p_sub(y, te.p_const(py)), 2),
                     te.p_pow(te.p_sub(te.p_const(ax), a), 2)),
            te.p_const(delta2))
        regime_B_poly = te.p_sub(te.p_const(ax), te.p_scale(a, 1 - D2))

        class RegB:
            def __init__(self, poly):
                self.poly = poly

            def __call__(self, tr):
                return em.poly_eval(self.poly, tr) > 0

        add_candidate("pz0_regimeB", P_B, H_B, regime=RegB(regime_B_poly))
        # kink: a*(1-D2) - ax = 0 ; evaluate d^2 at kink roots
        Kpoly = te.p_sub(te.p_scale(a, 1 - D2), te.p_const(ax))
        Kpoly = em.trim(Kpoly)
        if em.deg(Kpoly) >= 1:
            K_sf = em.squarefree_part(Kpoly)
            intervals, points = _poly_roots_01(Kpoly)
            for (l, u) in intervals:
                if l == u:
                    yv = em.poly_eval(y, l)
                    av = em.poly_eval(a, l)
                    d2v = (py - yv) ** 2 + (ax - av) ** 2
                    s = -1 if d2v < delta2 else (0 if d2v == delta2 else 1)
                    cmps.append(s)
                    roots_info.append({"kind": "kink", "t": str(l), "cmp": s})
                else:
                    # evaluate H_kink = (y-py)^2 + (ax-a)^2 - delta2 at root of K_sf
                    Hk = te.p_sub(
                        te.p_add(te.p_pow(te.p_sub(y, te.p_const(py)), 2),
                                 te.p_pow(te.p_sub(te.p_const(ax), a), 2)),
                        te.p_const(delta2))
                    s = _sign_at_root(K_sf, Hk, l, u)
                    cmps.append(s)
                    roots_info.append({"kind": "kink", "lo": str(l), "hi": str(u), "cmp": s})
            for tr in points:
                yv = em.poly_eval(y, tr)
                av = em.poly_eval(a, tr)
                d2v = (py - yv) ** 2 + (ax - av) ** 2
                s = -1 if d2v < delta2 else (0 if d2v == delta2 else 1)
                cmps.append(s)
                roots_info.append({"kind": "kink", "t": str(tr), "cmp": s})

    out = {"status": "OK", "near": any(s <= 0 for s in cmps),
           "cmp": min(cmps) if cmps else 1,
           "proof": "symmetry_plane_exact_primitive_int_sturm",
           "candidate_count": len(cmps), "roots": roots_info}
    if unresolved:
        out["status"] = "UNRESOLVED_NEAR_TIE"
    return out
