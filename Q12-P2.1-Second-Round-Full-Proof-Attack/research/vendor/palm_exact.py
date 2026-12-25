# -*- coding: utf-8 -*-
"""Palm ellipsoid exact membership over K = Q(cos(21/100), sin(21/100)) and
certified rational-interval boundary-distance comparison (fail-closed on exact tie).

Research prototype only (not production code).
"""
from fractions import Fraction as F
import kfield as kf
from kfield import K, K0, K1, QIv

PALM = [F(252, 1000), F(-140, 1000), F(68, 1000)]  # ARM.palm (x,y,z)
PALM_R = [F(28, 1000), F(50, 1000), F(17, 1000)]   # ARM.palmR (rx,ry,rz)


def palm_local_K(hand_s, p):
    """Local coordinates (qx,qy,qz) in K; matches rotY(x-s*palm[0], z-palm[2], s*0.21)."""
    px, py, pz = [F(x) for x in p]
    s = F(hand_s)
    lx = px - s * PALM[0]
    lz = pz - PALM[2]
    c = K.cos()
    sn = K.sin()
    qx = K.rat(lx) * c + K.rat(s * lz) * sn
    qz = K.rat(-s * lx) * sn + K.rat(lz) * c
    qy = K.rat(py - PALM[1])
    return qx, qy, qz


def palm_q_K(hand_s, p):
    qx, qy, qz = palm_local_K(hand_s, p)
    rx2 = PALM_R[0] ** 2
    ry2 = PALM_R[1] ** 2
    rz2 = PALM_R[2] ** 2
    return qx * qx / K.rat(rx2) + qy * qy / K.rat(ry2) + qz * qz / K.rat(rz2)


def palm_contains_K(hand_s, p):
    """Exact membership under R-DEC analytic closure: True iff Q(p) <= 1.
    Returns (inside_or_on, sign(Q-1), proof_kind)."""
    Q = palm_q_K(hand_s, p)
    sgn = (Q - K1).sign()
    return (sgn <= 0), sgn, "palm_K_structural_zero_plus_taylor_interval"


def _sqrt_upper(q, iters=70):
    q = F(q)
    if q <= 0:
        return F(0)
    lo, hi = F(0), max(F(1), q)
    for _ in range(iters):
        m = (lo + hi) / 2
        if m * m <= q:
            lo = m
        else:
            hi = m
    return hi


def palm_near_interval(hand_s, p, delta, n_terms=26):
    """Certified interval reduction of rotated palm distance to an axis-aligned rational
    ellipsoid near test (Lipschitz bound). Returns OK or UNRESOLVED_PALM_TIE."""
    import p2_exact_algorithms as pa
    delta = F(delta)
    rx, ry, rz = PALM_R
    qx, qy, qz = palm_local_K(hand_s, p)
    # local y is rational (qy is rational)
    qy_rat = F(p[1]) - PALM[1]
    for nt in range(16, n_terms + 1, 5):
        ix = qx.value_iv(nt)
        iz = qz.value_iv(nt)
        if ix is None or iz is None:
            continue
        cx = (ix.lo + ix.hi) / 2
        cz = (iz.lo + iz.hi) / 2
        dxr = max(abs(ix.lo - cx), abs(ix.hi - cx))
        dzr = max(abs(iz.lo - cz), abs(iz.hi - cz))
        rb = _sqrt_upper(dxr * dxr + dzr * dzr)
        if delta - rb > 0:
            res_lo = pa.ellipsoid_exact_near([cx, qy_rat, cz], [F(0), F(0), F(0)], [rx, ry, rz], delta - rb)
            if res_lo["near"]:
                return {"status": "OK", "near": True, "cmp": -1,
                        "method": "palm_K_interval_lipschitz_ellipsoid_exact",
                        "detail": {"terms": nt, "radius_bound": str(rb), "decision": "center_le_delta_minus_r"}}
        res_hi = pa.ellipsoid_exact_near([cx, qy_rat, cz], [F(0), F(0), F(0)], [rx, ry, rz], delta + rb)
        if not res_hi["near"]:
            return {"status": "OK", "near": False, "cmp": 1,
                    "method": "palm_K_interval_lipschitz_ellipsoid_exact",
                    "detail": {"terms": nt, "radius_bound": str(rb), "decision": "center_gt_delta_plus_r"}}
    return {"status": "UNRESOLVED_PALM_TIE", "near": None, "cmp": None,
            "method": "palm_K_interval_lipschitz_ellipsoid_exact", "detail": {"terms": n_terms}}
