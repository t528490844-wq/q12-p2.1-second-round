# -*- coding: utf-8 -*-
"""
Exact near comparator prototype for 5 flat-capped Bezier frusta (parts 2, 8, 9, 12, 13).
Uses quadratic field K = Q(w) with w = rho_p >= 0 (w^2 = rho_p^2 rational), exact Sturm / Sturm-Tarski over K.
Cross-checked against independent Decimal(prec=80) minimization oracle on real part geometry.
Research-only evidence (TESTED prototype + exact algebraic certificates for tested cases); not production code.
"""
import json
import math
import os
import sys
import time
from decimal import Decimal, getcontext
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exact_math as em
from quadratic_field import (
    Surd, k_add, k_sub, k_mul, k_scale, k_deriv, k_eval, k_squarefree, k_gcd, k_trim, k_deg,
    k_sturm_chain, k_roots_in_open, k_sign_at_isolated_root, k_is_zero,
)
from p2_exact_algorithms import sqrt_fraction_exact_if_square

getcontext().prec = 80
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "research-data")
os.makedirs(OUT_DIR, exist_ok=True)


def to_frac_dec(v):
    return Fraction(str(v))


# Real source constants (decimal literal exact rational model R-DEC)
NECK = {"a": ["0", "0.56", "-0.004"], "b": ["0", "0.79", "-0.004"], "ra": "0.09", "rb": "0.074"}
ARM_SH = ["0.215", "0.44", "0.006"]
ARM_EL = ["0.255", "0.16", "0.02"]
ARM_WR = ["0.255", "-0.082", "0.06"]
R_UPPER = ["0.04", "0.046", "0.038"]
R_FORE = ["0.044", "0.048", "0.034"]


def part_frustum_spec(part_id):
    if part_id == 2:
        A = [Fraction(x) for x in NECK["a"]]
        B = [Fraction(x) for x in NECK["b"]]
        rA, rM, rB = Fraction(NECK["ra"]), (Fraction(NECK["ra"]) + Fraction(NECK["rb"])) / 2, Fraction(NECK["rb"])
    elif part_id in (8, 9):
        s = -1 if part_id == 8 else 1
        A = [Fraction(ARM_SH[0]) * s, Fraction(ARM_SH[1]), Fraction(ARM_SH[2])]
        B = [Fraction(ARM_EL[0]) * s, Fraction(ARM_EL[1]), Fraction(ARM_EL[2])]
        rA, rM, rB = [Fraction(x) for x in R_UPPER]
    elif part_id in (12, 13):
        s = -1 if part_id == 12 else 1
        A = [Fraction(ARM_EL[0]) * s, Fraction(ARM_EL[1]), Fraction(ARM_EL[2])]
        B = [Fraction(ARM_WR[0]) * s, Fraction(ARM_WR[1]), Fraction(ARM_WR[2])]
        rA, rM, rB = [Fraction(x) for x in R_FORE]
    else:
        raise ValueError(part_id)
    # quadratic Bezier r(t) = rA(1-t)^2 + 2 rM t(1-t) + rB t^2 = a t^2 + b t + c
    c = rA
    a = rA - 2 * rM + rB
    b = 2 * (rM - rA)
    # r'(t) = 2 a t + b
    rp_poly = [b, 2 * a]  # ascending
    r_poly = [c, b, a]    # ascending
    return A, B, (a, b, c), r_poly, rp_poly


def frustum_exact_near(p, A, B, a_b_c, delta=None, delta_sq=None):
    p = [Fraction(x) for x in p]
    A = [Fraction(x) for x in A]
    B = [Fraction(x) for x in B]
    delta2 = Fraction(delta_sq) if delta_sq is not None else Fraction(delta) ** 2
    a, b, c = a_b_c
    L2 = sum((B[i] - A[i]) ** 2 for i in range(3))
    rel = [p[i] - A[i] for i in range(3)]
    tp = sum(rel[i] * (B[i] - A[i]) for i in range(3)) / L2
    ex = [rel[i] - tp * (B[i] - A[i]) for i in range(3)]
    rho2 = sum(v * v for v in ex)
    assert rho2 >= 0
    w_exact = sqrt_fraction_exact_if_square(rho2)
    if w_exact is not None:
        # rational field K = Q
        C = lambda v: Fraction(v)
        w_el = w_exact
        is_surd = False
    else:
        C = lambda v: Surd(Fraction(v), 0, rho2)
        w_el = Surd(0, 1, rho2)
        is_surd = True

    r_poly = [C(c), C(b), C(a)]
    rp_poly = [C(b), C(2 * a)]
    # F(t) = L2*(t - tp) + (r(t) - w)*r'(t)  (half derivative of D^2_side)
    t_minus_tp = [C(-tp), C(1)]
    term1 = k_scale(t_minus_tp, C(L2))
    r_minus_w = [r_poly[0] - w_el, r_poly[1], r_poly[2]]
    F = k_add(term1, k_mul(r_minus_w, rp_poly))
    F_sf = k_squarefree(F) if k_deg(F) >= 1 else F
    z_el = C(0)

    # S_lateral(t) = D^2_side(t) - delta2 = L2*(t-tp)^2 + (r(t)-w)^2 - delta2
    sq_t = k_mul(t_minus_tp, t_minus_tp)
    S_lat = k_sub(k_add(k_scale(sq_t, C(L2)), k_mul(r_minus_w, r_minus_w)), [C(delta2)])

    # Isolate rational superset roots via F_sq(t) = (L2(t-tp)+r r')^2 - rho2 (r')^2 over Q
    # F = U(t) + w V(t): U = L2(t-tp) + r*r', V = -r'
    r_rat = [c, b, a]
    rp_rat = [b, 2 * a]
    U_rat = em.poly_add(em.poly_scale([-tp, Fraction(1)], L2), em.poly_mul(r_rat, rp_rat))
    V_rat = em.poly_scale(rp_rat, -1)
    F_sq_rat = em.poly_sub(em.poly_mul(U_rat, U_rat), em.poly_scale(em.poly_mul(V_rat, V_rat), rho2))
    F_sq_rat = em.trim(F_sq_rat)
    iso_cells, iso_stats = em.isolate_real_roots(F_sq_rat) if em.deg(F_sq_rat) >= 1 else ([], {"bisections": 0})

    # Convert cells to open intervals with rational endpoints non-root of F over K and K-root count 0 or 1
    k_ch_F = k_sturm_chain(F_sf) if k_deg(F_sf) >= 1 else None
    Rb = em.cauchy_root_bound(F_sq_rat) if em.deg(F_sq_rat) >= 1 else Fraction(0)
    outer_L, outer_U = -Rb - 2, Rb + 2
    sep_fsq = em.separation_bound_real_roots(F_sq_rat)[0] if em.deg(F_sq_rat) >= 1 else Fraction(1)

    bset = {outer_L, outer_U}
    point_roots_F = []
    for cell in iso_cells:
        if cell["type"] == "point":
            m = cell["value"]
            bset.add(m)
            x_m = Surd(m, 0, rho2) if is_surd else m
            if k_eval(F, x_m) == z_el:
                point_roots_F.append(m)
        else:
            bset.add(cell["lo"])
            bset.add(cell["hi"])
    vals = sorted(bset)
    cells_all = [(a0, b0) for a0, b0 in zip(vals[:-1], vals[1:]) if b0 > a0]
    clean_intervals = []
    for l0, u0 in cells_all:
        d = min((u0 - l0) / 4, sep_fsq / 4)
        l, u = l0, u0
        if k_eval(F, Surd(l, 0, rho2) if is_surd else l) == z_el:
            l = l0 + d
        if k_eval(F, Surd(u, 0, rho2) if is_surd else u) == z_el:
            u = u0 - d
        if l >= u:
            continue
        assert k_eval(F, Surd(l, 0, rho2) if is_surd else l) != z_el
        assert k_eval(F, Surd(u, 0, rho2) if is_surd else u) != z_el
        cnt = k_roots_in_open(k_ch_F, l, u) if k_ch_F else 0
        assert cnt in (0, 1), f"unexpected multi-root cell over K: {cnt}"
        if cnt == 1:
            clean_intervals.append((l, u))

    # total K root count check over outer interval (non-root endpoints)
    total_K_cnt = k_roots_in_open(k_ch_F, outer_L, outer_U) if k_ch_F else 0
    assert total_K_cnt == len(clean_intervals) + len(set(point_roots_F)), (total_K_cnt, len(clean_intervals), len(point_roots_F))

    # Evaluate candidate signs vs delta^2: each candidate <=0 iff near true (all candidates on boundary)
    best_info = {"lateral_root_count": total_K_cnt, "point_roots": len(set(point_roots_F)), "intervals_checked": len(clean_intervals)}
    near = False
    proof_kind = None
    cmp_values = []

    # End disks (exact membership of rho_p <= rA etc. decided by rho2 vs rA^2)
    rA = c
    rB = a + b + c
    assert rA > 0 and rB > 0 and all(r_poly_val > 0 for r_poly_val in [c + b * Fraction(i, 100) + a * Fraction(i, 100) ** 2 for i in range(101)]), "nonpositive radius"
    # bottom disk t=0
    if rho2 <= rA * rA:
        d2_bot = C(L2 * tp * tp)
    else:
        d2_bot = C(L2 * tp * tp + rho2 + rA * rA) + w_el * C(-2 * rA)
    # top disk t=1
    if rho2 <= rB * rB:
        d2_top = C(L2 * (1 - tp) ** 2)
    else:
        d2_top = C(L2 * (1 - tp) ** 2 + rho2 + rB * rB) + w_el * C(-2 * rB)
    for label, d2v in (("bottom_disk", d2_bot), ("top_disk", d2_top)):
        cmpv = (d2v - delta2).sign() if hasattr(d2v, "sign") else (-1 if d2v < delta2 else (0 if d2v == delta2 else 1))
        cmp_values.append((label, cmpv))
        if cmpv <= 0:
            near = True
            if proof_kind is None or proof_kind.endswith("gt") or cmpv == 0:
                proof_kind = "disk_tie" if cmpv == 0 else "disk_lt"

    lat_signs = []
    # point roots (rational t in K)
    for m in sorted(set(point_roots_F)):
        x_m = Surd(m, 0, rho2) if is_surd else m
        assert k_eval(F, x_m) == z_el
        if m <= 0 or m >= 1:
            continue
        sval = k_eval(S_lat, x_m)
        sgn = sval.sign() if hasattr(sval, "sign") else (-1 if sval < 0 else (0 if sval == 0 else 1))
        lat_signs.append(sgn)
    # interval roots via Sturm-Tarski over K; exact membership t* in (0,1) via S=t and S=t-1 signs
    for (l, u) in clean_intervals:
        sg = k_sign_at_isolated_root(F_sf, S_lat, l, u)
        s_t0 = k_sign_at_isolated_root(F_sf, [C(0), C(1)], l, u)
        s_tm1 = k_sign_at_isolated_root(F_sf, [C(-1), C(1)], l, u)
        if s_t0 > 0 and s_tm1 < 0:
            lat_signs.append(sg)

    for sg in lat_signs:
        cmp_values.append(("lateral", sg))
        if sg <= 0:
            near = True
            if sg == 0:
                proof_kind = "lateral_tie"
            elif proof_kind is None:
                proof_kind = "lateral_lt"

    # Also include lateral endpoint rim values explicitly? Covered by disk closest points (disk includes its rim circle), so completeness holds.
    # Verify mathematical lower bound consistency via minimum squared distance interval check with Decimal oracle below.
    if not near:
        proof_kind = "all_candidates_strictly_gt"
    best_info["proof_kind"] = proof_kind
    best_info["rho2_is_square"] = (w_exact is not None)
    return near, best_info, tp, rho2, L2


def frustum_contains_exact(p, A, B, rA, rM, rB):
    dx, dy, dz = [B[i] - A[i] for i in range(3)]
    L2 = dx * dx + dy * dy + dz * dz
    t = ((p[0] - A[0]) * dx + (p[1] - A[1]) * dy + (p[2] - A[2]) * dz) / L2
    if t < 0 or t > 1:
        return False
    u = 1 - t
    r = rA * u * u + 2 * rM * t * u + rB * t * t
    ex = p[0] - (A[0] + dx * t)
    ey = p[1] - (A[1] + dy * t)
    ez = p[2] - (A[2] + dz * t)
    return ex * ex + ey * ey + ez * ez <= r * r


def _dec_exact(x):
    if isinstance(x, Fraction):
        return Decimal(x.numerator) / Decimal(x.denominator)
    return Decimal(str(x))


def decimal_frustum_min_d(pf, A_f, B_f, rA_f, rM_f, rB_f):
    """Independent Decimal(prec=80) oracle for min distance to frustum boundary.
    Uses exact Decimal rationals, disk exact formulas, and bracketed derivative sign-change bisection
    for all sign changes of analytic d(D^2)/dt on [0,1] (no unimodality assumption, no float conversion)."""
    A = [_dec_exact(x) for x in A_f]
    B = [_dec_exact(x) for x in B_f]
    p = [_dec_exact(x) for x in pf]
    d = [B[i] - A[i] for i in range(3)]
    L2 = sum(x * x for x in d)
    rel = [p[i] - A[i] for i in range(3)]
    tp = sum(rel[i] * d[i] for i in range(3)) / L2
    ex = [rel[i] - tp * d[i] for i in range(3)]
    rho = sum(v * v for v in ex).sqrt()
    rA, rM, rB = _dec_exact(rA_f), _dec_exact(rM_f), _dec_exact(rB_f)
    a = rA - 2 * rM + rB
    b = 2 * (rM - rA)
    c = rA

    def r_of(t):
        return a * t * t + b * t + c

    def rp_of(t):
        return 2 * a * t + b

    def half_dD2(t):
        return L2 * (t - tp) + (r_of(t) - rho) * rp_of(t)

    d0 = (L2 * tp * tp + max(Decimal(0), rho - rA) ** 2).sqrt()
    d1 = (L2 * (1 - tp) ** 2 + max(Decimal(0), rho - rB) ** 2).sqrt()
    best_d2 = min(d0 * d0, d1 * d1)
    N = 20000
    prev_t = Decimal(0)
    prev_g = half_dD2(prev_t)
    min_cands = []
    for k in range(1, N + 1):
        t = Decimal(k) / Decimal(N)
        g = half_dD2(t)
        # detect local min by derivative crossing from <0 to >=0 (or grid endpoint minimum bracket)
        if prev_g <= 0 and g >= 0 and (prev_g < 0 or g > 0):
            lo, hi = prev_t, t
            flo = prev_g
            for _ in range(150):
                m = (lo + hi) / 2
                fm = half_dD2(m)
                if (flo <= 0 <= fm) or (flo >= 0 >= fm):
                    hi = m
                else:
                    lo, flo = m, fm
            t_star = (lo + hi) / 2
            min_cands.append(L2 * (t_star - tp) ** 2 + (rho - r_of(t_star)) ** 2)
        prev_t, prev_g = t, g
    if min_cands:
        best_d2 = min([best_d2] + min_cands)
    return best_d2.sqrt(), (d0, d1)


def main():
    delta_dec = Fraction(4330127018922193, 10**18)
    delta_f64 = Fraction(0.004330127018922193)
    out = {"kind": "frusta_exact_near_prototype_verification_not_production_test",
           "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "parts": [], "all_ok": True}
    specs = {}
    for pid in (2, 8, 9, 12, 13):
        A, B, abc, r_poly, rp_poly = part_frustum_spec(pid)
        specs[pid] = (A, B, abc)
        a, b, c = abc
        rA, rB = c, a + b + c
        # Bezier control midpoint rMid_c from polynomial coeff a = rA - 2*rMid_c + rB
        rMid = (rA + rB - a) / 2
        assert rA - 2 * rMid + rB == a and 2 * (rMid - rA) == b
        # sample test points: axis interior, axis exterior, radial offsets inside/outside, near lateral, near caps, exact support-plane ties
        pts = []
        for t in [Fraction(-1, 10), Fraction(0), Fraction(1, 10), Fraction(1, 2), Fraction(4, 5), Fraction(1), Fraction(11, 10)]:
            rt = a * t * t + b * t + c
            for rf in [Fraction(0), rt * Fraction(1, 2), rt, rt + delta_dec, rt - delta_dec, rt + 2 * delta_dec, rt - 2 * delta_dec]:
                if rf < 0:
                    continue
                # place along local x-offset relative to axis at parameter t: p = A + t*(B-A) + (rf, 0, 0) rotated? offset orthogonal to axis d
                # build orthogonal unit vector e1 = normalize(cross(d, ez_axis)) exact rational if nonzero
                d = [B[i] - A[i] for i in range(3)]
                # choose e0 = cross(d, (0,0,1)) if nonzero else cross(d,(1,0,0))
                # p = A + t*d + (rf,0,0); orthogonal projection and rho_p are computed exactly from this rational point
                p = [A[i] + t * d[i] for i in range(3)]
                p[0] += rf
                pts.append((f"t={t},shift_x={rf}", p))
        # deterministic pseudo-random extra points
        import random
        rng = random.Random(1000 + pid)
        for k in range(40):
            t = Fraction(rng.randint(-20, 120), 100)
            ox = Fraction(rng.randint(-80, 80), 1000)
            oy = Fraction(rng.randint(-80, 80), 1000)
            p = [A[i] + t * (B[i] - A[i]) for i in range(3)]
            p = [p[0] + ox, p[1] + oy, p[2] + Fraction(rng.randint(-50, 50), 1000)]
            pts.append((f"rand{k}", p))

        # Add exact lateral tie test? Lateral tie requires solving algebraic value equality; test exact plane-cap ties instead:
        # Bottom cap plane support normal: p = A - delta*n with n = -(B-A)/L (unit along axis): p = A - delta * (B-A)/L where L^2 may not be square.
        # For NECK A,B along y (dx=dz=0) L^2 = dy^2 perfect square -> exact rational support-plane tie!
        if L2_is_square(L2_of(A, B)):
            L = sqrt_fraction_exact_if_square(L2_of(A, B))
            e_unit = [(B[i] - A[i]) / L for i in range(3)]
            # bottom cap normal is -e_unit: p_out = A - (rA? no bottom cap closest point for p on axis): p = A - delta * e_unit is along axis, distance to bottom disk = delta exact (axis point, rho_p=0 <= rA)
            p_tie_bot = [A[i] - delta_dec * e_unit[i] for i in range(3)]
            p_tie_top = [B[i] + delta_dec * e_unit[i] for i in range(3)]
            # for p on axis outside bottom cap, nearest point on bottom disk is A itself (center of disk, rho=0), distance = delta exact!
            # verify center A is on boundary: yes t=0 disk interior point is boundary point of solid!
            for label, pt in (("cap_bottom_exact_tie", p_tie_bot), ("cap_top_exact_tie", p_tie_top)):
                nr, inf, tp, rho2, L2v = frustum_exact_near(pt, A, B, abc, delta=delta_dec)
                ok_t = nr and inf["proof_kind"] in ("disk_tie", "lateral_tie")
                out["parts"].append({"part_id": pid, "label": label, "near": nr, "info": inf, "ok": ok_t})
                if not ok_t:
                    out["all_ok"] = False
                    print("FAIL CAP TIE", pid, label, nr, inf)
                else:
                    print("PASS CAP TIE", pid, label, inf["proof_kind"])

        mismatches = 0
        non_surd_count = 0
        checked = 0
        max_err = Decimal(0)
        for label, p in pts:
            nr, inf, tp, rho2, L2v = frustum_exact_near(p, A, B, abc, delta=delta_dec)
            if not inf["rho2_is_square"]:
                non_surd_count += 1
            # Decimal oracle min boundary distance vs exact delta_dec (exact Decimal Fraction inputs)
            dmin_dec, (d0, d1) = decimal_frustum_min_d(p, A, B, rA, rMid, rB)
            margin = abs(dmin_dec - (Decimal(4330127018922193) / Decimal(10 ** 18)))
            oracle_exp = dmin_dec <= (Decimal(4330127018922193) / Decimal(10 ** 18))
            if margin < Decimal("1e-25"):
                # numerical oracle within 1e-25 of delta: exact decision must have algebraic tie or exact certificate
                exact_tie_or_close = nr and inf["proof_kind"].endswith("tie")
                if not exact_tie_or_close:
                    print("CLOSE NON-TIE", pid, label, nr, inf["proof_kind"], margin)
                    out["all_ok"] = False
                continue
            ok = (nr == oracle_exp)
            checked += 1
            if not ok:
                mismatches += 1
                if mismatches <= 3:
                    print("MISMATCH", pid, label, "exact=", nr, inf["proof_kind"], "oracle_d=", str(dmin_dec)[:25])
        part_ok = (mismatches == 0)
        out["parts"].append({
            "part_id": pid, "random_and_structured_points_tested": checked,
            "surd_field_cases": non_surd_count, "decimal_oracle_mismatches": mismatches,
            "ok": part_ok,
        })
        if not part_ok:
            out["all_ok"] = False
        print(f"PART {pid}: checked={checked}, surd_cases={non_surd_count}, mismatches={mismatches}, ok={part_ok}")

    # Also exact binary64 delta tie family on NECK bottom cap? Cap plane normal unit along y: p = A_y - delta_f64 => delta is coordinate difference exact rational -> exact tie under delta_f64!
    A2, B2, abc2 = specs[2]
    for sgn, base_y in ((-1, A2[1]), (1, B2[1])):
        p = [A2[0], base_y + sgn * delta_f64, A2[2]]
        nr, inf, tp, rho2, _ = frustum_exact_near(p, A2, B2, abc2, delta=delta_f64)
        ok = nr and inf["proof_kind"] == "disk_tie"
        print("NECK binary64 delta exact cap tie:", sgn, nr, inf["proof_kind"], "ok=", ok)
        out["parts"].append({"part_id": 2, "label": f"neck_binary64_delta_cap_tie_{sgn}", "ok": ok, "info": inf})
        out["all_ok"] = out["all_ok"] and ok

    with open(os.path.join(OUT_DIR, "frusta-verification.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, default=str)
    print("FRUSTA ALL_OK =", out["all_ok"])


def L2_of(A, B):
    return sum((B[i] - A[i]) ** 2 for i in range(3))


def L2_is_square(q):
    return sqrt_fraction_exact_if_square(q) is not None


if __name__ == "__main__":
    main()
